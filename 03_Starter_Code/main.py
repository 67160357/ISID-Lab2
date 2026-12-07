"""Gradio User Interface — รันด้วย:  python main.py   แล้วเปิด http://127.0.0.1:7860

UI ถูกเตรียมให้ครบแล้ว นักศึกษาไม่ต้องแก้ไฟล์นี้ (แก้ได้ถ้าอยากตกแต่งเพิ่ม)
"""
import gradio as gr

import config
from integration_controller import answer

EXAMPLES = [
    ["65010001", "วันนี้ฉันมีเรียนวิชาอะไรบ้าง?"],
    ["65010001", "ห้องไหนว่างช่วง 13:00–15:00?"],
    ["65010001", "หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?"],
]


def build_ui() -> gr.Blocks:
    with gr.Blocks(title="Personal Smart Campus Assistant") as demo:
        gr.Markdown("# Personal Smart Campus Assistant\n"
                    f"วันที่อ้างอิงของแล็บ: **{config.REFERENCE_DATE}** ({config.TIMEZONE})")
        with gr.Row():
            student_id = gr.Textbox(label="Student ID", value="65010001", scale=1)
            mode = gr.Radio(["rule", "gemini"], value=config.ROUTER_MODE, label="Router mode (gemini = ทางเลือก)", scale=1)
        question = gr.Textbox(label="คำถาม", placeholder="เช่น วันนี้ฉันมีเรียนวิชาอะไรบ้าง?")
        submit = gr.Button("ส่งคำถาม", variant="primary")
        output = gr.Textbox(label="คำตอบ", lines=12, interactive=False)
        gr.Examples(EXAMPLES, inputs=[student_id, question])
        submit.click(answer, inputs=[student_id, question, mode], outputs=output, api_name="answer")
        question.submit(answer, inputs=[student_id, question, mode], outputs=output, api_name=False)
    return demo


if __name__ == "__main__":
    build_ui().launch(server_name="127.0.0.1", server_port=7860)
