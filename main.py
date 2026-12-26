from src.logger import configure_logging
from src.pipeline import ask,build_hr_assistant

def main():
    configure_logging()
    print("Connecting to the HR policy assistant")
    
    agent,cache =build_hr_assistant()
    print("Assistant ready! \n")

    demo_questions=[
        "How many paid annual leave days do I get ?",
        "What is the notice period during probation?",
        "Can I work from home everyday?",
        "What happens to my leave during my notice period?",
        "How many weeks of maternity leave am I entitled to ?"
    ]

    for q in demo_questions:
        print("="*60)
        print("QUESTION:",q)
        print("="*60)
        answer = ask(agent, cache, q)
        print("ANSWER:",answer)
        print("="*60)
        print()

if __name__=="__main__":
    main()
