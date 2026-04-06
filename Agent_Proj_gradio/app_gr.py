import time
import gradio as gr
from agent.react_agent import ReactAgent

# 初始化 Agent
agent = ReactAgent()


def chat_logic(prompt, history):
    # 【优化2】：在开始调用大模型前，先输出一个占位符状态
    yield "⏳ 智能客服思考中..."

    res_stream = agent.execute_stream(prompt)

    full_response = ""
    has_real_content = False  # 标志位：记录是否已经开始输出有意义的字符

    for chunk in res_stream:
        for char in chunk:
            full_response += char
            time.sleep(0.01)

            # 动态过滤机器人复述的问题
            display_text = full_response
            if prompt.startswith(display_text):
                display_text = ""
            elif display_text.startswith(prompt):
                display_text = display_text[len(prompt):].lstrip("\n:：,， ")

            # 如果经过过滤后，display_text 不为空，说明真正的回复开始生成了
            if display_text.strip():
                has_real_content = True

            # 【优化2】：根据状态决定展示什么内容
            if has_real_content:
                yield display_text
            else:
                yield "⏳ 智能客服思考中..."


# 保持新版的字典格式开场白
welcome_msg = [
    {"role": "assistant", "content": "我是智扫通机器人，欢迎咨询相关业务！"}
]

demo = gr.ChatInterface(
    fn=chat_logic,
    title="智扫通机器人智能客服",
    chatbot=gr.Chatbot(
        value=welcome_msg,
        height=600,
        # 【优化1】：增加用户和机器人的头像 (可以是本地路径，也可以是网络图片)
        avatar_images=[
            "https://api.dicebear.com/7.x/notionists/svg?seed=User",  # 用户头像 (卡通人像)
            "https://api.dicebear.com/7.x/bottts/svg?seed=Agent"  # 机器人头像 (机器头)
        ]
    ),
    textbox=gr.Textbox(
        placeholder="请输入您的问题...",
        container=False,
        scale=7
    )
)

if __name__ == "__main__":
    demo.launch()