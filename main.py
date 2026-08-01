from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers import pipeline
#加载模型和分词器
model = AutoModelForCausalLM.from_pretrained(
    "microsoft/Phi-3-mini-4k-instruct",
    device_map="cuda",
    torch_dtype="auto",
    # trust_remote_code=True,
)  # 替换为你想使用的模型名称
tokenizer = AutoTokenizer.from_pretrained("microsoft/Phi-3-mini-4k-instruct")



generator = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    return_full_text=False,
    max_new_tokens=500,
    do_sample=False,
)

messages = [
    {
        "role": "user",
        "content": "讲一个中文笑话"
    }
]

output = generator(messages)

print(output[0]["generated_text"])