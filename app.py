from __future__ import annotations

from pathlib import Path

import streamlit as st

from core.llm_generator import LLMGenerator, LLMSettings
from core.pipeline import ScriptPipeline
from core.qa_pipeline import QAPipeline
from utils.config import get_project_paths, get_settings
from utils.io import load_json, load_yaml, to_pretty_json


BASE_DIR = Path(__file__).resolve().parent
STATE_KEYS = [
    "script_result",
    "script_final_text",
    "script_error",
    "qa_result",
    "qa_final_text",
    "qa_error",
]


@st.cache_resource
def build_services() -> dict:
    paths = get_project_paths(BASE_DIR)
    hotels = load_json(paths["hotels_json"])
    script_style_skill = load_yaml(paths["style_skill_yaml"])
    qa_style_skill = load_yaml(paths["style_skill_qa_yaml"])
    qa_examples = load_yaml(paths["qa_examples_yaml"])
    settings = get_settings()
    llm = LLMGenerator(
        LLMSettings(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            model=settings.openai_model,
        )
    )
    return {
        "hotels": hotels,
        "qa_examples": qa_examples.get("qa_examples", []),
        "script_pipeline": ScriptPipeline(hotels=hotels, style_skill=script_style_skill, llm_generator=llm),
        "qa_pipeline": QAPipeline(hotels=hotels, qa_style_skill=qa_style_skill, llm_generator=llm),
    }


def init_state() -> None:
    st.session_state.setdefault("script_result", None)
    st.session_state.setdefault("script_final_text", "")
    st.session_state.setdefault("script_error", "")
    st.session_state.setdefault("qa_result", None)
    st.session_state.setdefault("qa_final_text", "")
    st.session_state.setdefault("qa_error", "")


def reset_state() -> None:
    for key in STATE_KEYS:
        st.session_state.pop(key, None)


def get_example_questions(qa_examples: list[dict], hotel_name: str) -> list[str]:
    return [item["question_text"] for item in qa_examples if item.get("hotel_name") == hotel_name]


def render_script_tab(script_pipeline: ScriptPipeline) -> None:
    with st.form("script_form"):
        hotel_name = st.text_input("酒店名称", placeholder="例如：上海外滩花间堂", key="script_hotel_name_input")
        col1, col2 = st.columns(2)
        with col1:
            duration = st.selectbox("时长", ["30秒", "60秒"], index=1, key="script_duration_select")
        with col2:
            style_intensity = st.selectbox("风格强度", ["light", "medium", "high"], index=1, key="script_style_select")
        submitted = st.form_submit_button("生成直播话术", use_container_width=True, type="primary", key="script_generate_button")

    if submitted:
        if not hotel_name.strip():
            st.session_state["script_error"] = "请先输入酒店名称。"
            st.session_state["script_result"] = None
            st.session_state["script_final_text"] = ""
        else:
            result = script_pipeline.run(
                hotel_query=hotel_name.strip(),
                duration=duration,
                style_intensity=style_intensity,
            )
            if not result["ok"]:
                st.session_state["script_error"] = result["error"]
                st.session_state["script_result"] = None
                st.session_state["script_final_text"] = ""
            else:
                st.session_state["script_error"] = ""
                st.session_state["script_result"] = result
                st.session_state["script_final_text"] = result["final_script"]

    if st.session_state["script_error"]:
        st.error(st.session_state["script_error"])

    result = st.session_state["script_result"]
    if result:
        match_info = result["match"]
        st.subheader("匹配结果")
        st.write(f"酒店：`{match_info['name']}`")
        st.write(f"城市：`{match_info['city']}`")
        st.write(f"核心定位：`{match_info['business_positioning']}`")
        st.write(f"适合人群：`{'、'.join(match_info['audience'])}`")
        st.write(f"匹配方式：`{match_info['match_type']}`，得分：`{match_info['score']:.1f}`")
        st.write(f"当前输出通道：`{result['output_channel']}`")
        if result["llm_error"]:
            st.warning(f"LLM 调用失败，已降级模板输出：`{result['llm_error']}`")

        st.subheader("中间过程")
        with st.expander("内容配置层（Content Config）", expanded=False):
            st.code(to_pretty_json(result["content_config"]), language="json")
        with st.expander("话术规划层（Script Plan）", expanded=False):
            st.code(to_pretty_json(result["script_plan"]), language="json")

    st.subheader("最终直播话术")
    st.text_area("直播口播", key="script_final_text", height=260)
    if st.session_state["script_final_text"]:
        st.code(st.session_state["script_final_text"], language="text")


def render_qa_tab(qa_pipeline: QAPipeline, hotels: list[dict], qa_examples: list[dict]) -> None:
    hotel_names = [hotel["name"] for hotel in hotels]

    with st.form("qa_form"):
        selected_hotel = st.selectbox("酒店选择", hotel_names, index=0, key="qa_hotel_select")
        example_questions = get_example_questions(qa_examples, selected_hotel)
        selected_example = st.selectbox(
            "示例问题（可选）",
            ["（不使用示例）", *example_questions],
            index=0,
            key="qa_example_select",
        )
        question_text = st.text_area(
            "问题输入",
            placeholder="例如：这家离外滩近吗？",
            key="qa_question_input",
        )
        col1, col2 = st.columns(2)
        with col1:
            answer_length = st.selectbox("回答长度", ["short", "medium"], index=1, key="qa_length_select")
        with col2:
            style_intensity = st.selectbox("风格强度", ["light", "medium", "high"], index=1, key="qa_style_select")
        submitted = st.form_submit_button("生成直播问答", use_container_width=True, type="primary", key="qa_generate_button")

    if submitted:
        final_question = question_text.strip()
        if not final_question and selected_example != "（不使用示例）":
            final_question = selected_example

        result = qa_pipeline.run(
            hotel_query=selected_hotel,
            question_text=final_question,
            answer_length=answer_length,
            style_intensity=style_intensity,
        )
        if not result["ok"]:
            st.session_state["qa_error"] = result["error"]
            st.session_state["qa_result"] = None
            st.session_state["qa_final_text"] = ""
        else:
            st.session_state["qa_error"] = ""
            st.session_state["qa_result"] = result
            st.session_state["qa_final_text"] = result["final_answer"]

    if st.session_state["qa_error"]:
        st.error(st.session_state["qa_error"])

    result = st.session_state["qa_result"]
    if result:
        st.subheader("路由与结果")
        st.write(f"酒店：`{result['hotel_name']}`（{result['city']}）")
        st.write(f"question_type：`{result['question_type']}`")
        st.write(f"匹配方式：`{result['match_type']}`，得分：`{result['match_score']:.1f}`")
        st.write(f"当前输出通道：`{result['output_channel']}`")
        if result["llm_error"]:
            st.warning(f"LLM 调用失败，已降级模板输出：`{result['llm_error']}`")

        with st.expander("Question Config", expanded=False):
            st.code(to_pretty_json(result["question_config"]), language="json")
        with st.expander("QA Plan", expanded=False):
            st.code(to_pretty_json(result["qa_plan"]), language="json")

    st.subheader("最终直播回答")
    st.text_area("问答口播", key="qa_final_text", height=220)
    if st.session_state["qa_final_text"]:
        st.code(st.session_state["qa_final_text"], language="text")


def main() -> None:
    st.set_page_config(page_title="酒店直播话术生成 Demo", page_icon="🏨", layout="wide")
    init_state()

    st.title("酒店直播话术生成 Demo")
    st.caption("规则骨架 + API 改写 + 模板保底")

    if st.button("重置所有状态", key="reset_all_button"):
        reset_state()
        st.rerun()

    services = build_services()
    script_pipeline: ScriptPipeline = services["script_pipeline"]
    qa_pipeline: QAPipeline = services["qa_pipeline"]
    api_enabled = script_pipeline.llm_generator.is_enabled()
    if api_enabled:
        st.success("API 已配置：优先走 LLM 改写，失败自动降级模板输出。")
    else:
        st.warning("未配置 API，当前所有功能都走模板保底输出。")

    tab1, tab2 = st.tabs(["直播话术", "直播问答"])
    with tab1:
        render_script_tab(script_pipeline)
    with tab2:
        render_qa_tab(qa_pipeline, services["hotels"], services["qa_examples"])


if __name__ == "__main__":
    main()
