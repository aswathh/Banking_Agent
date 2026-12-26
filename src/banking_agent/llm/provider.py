from langchain_groq import ChatGroq

from banking_agent.config import settings

def get_llm(temperature:float=0.0):
    return ChatGroq(
        model= settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=temperature,
        max_retries=2,
    )

if __name__ == "__main__":
    reply = get_llm().invoke("Say 'banking agent ready' and nothing else.")
    print(reply.content)
    print(reply.usage_metadata)


