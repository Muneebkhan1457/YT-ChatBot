from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.schema.runnable import RunnableSequence
from dotenv import load_dotenv

load_dotenv()

model=ChatMistralAi(
    model='mistral-large-2512',
    temprature=0.2
)

parser=StrOutputParser()

remplate=PromptTemplate(
    template="Write a essay on {topic}",
    input_variables='topic'
)

chain=RunnableSequence(
    remplate,model,parser
)
result=chain.invoke({'topic':'Ai'})
print(result)
