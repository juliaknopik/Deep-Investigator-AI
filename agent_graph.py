import os
from typing import TypedDict, List
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END

# Agents' memory
class AgentState(TypedDict):
    topic: str
    report: str
    critic_feedback: str
    revision_count: int
    research_depth: int
    language: str
    config: dict
    max_revisions: int

# Researcher
def research_node(state: AgentState):
    
    iteration = state.get('revision_count', 0)
    
    print(f"\n--- STEP: RESEARCH (Try {iteration + 1}) ---")
    
    lang = state.get('language', 'Polski')
    topic = state.get('topic', '')
    depth = state.get('research_depth', 3)
    
    # FIX LOGIC
    feedback = state.get('critic_feedback', "") if iteration > 0 else None
    previous_report = state.get('report', "") if iteration > 0 else None
    
    from researcher_critic import run_deep_research
    
    new_report = run_deep_research(
        topic=topic, 
        language=lang, 
        feedback=feedback,        
        prev_report=previous_report, 
        depth=depth
    )
    
    return {"report": new_report, "revision_count": iteration + 1}

# Grading the report
def critic_node(state: AgentState):
    
    print("\n⚖️ --- STEP: CRITICISM ---")
    
    config = state.get("config", {})
    rygor = config.get("strictness", "Standard")
    lang = state.get('language', 'Polski')
    
    from researcher_critic import evaluate_report
    feedback = evaluate_report(state['report'], rygor, lang) 
    
    return {"critic_feedback": feedback}

# DECISION-MAKING LOGIC
def should_continue(state: AgentState):
    max_limit = state.get('max_revisions', 2)
    fb = state.get('critic_feedback', "").upper()
    
    success_keywords = ["POZYTYWNA", "POSITIVE", "POSITIV", "ZATWIERDZONO", "ZAAKCEPTOWANO"]
    
    if any(word in fb for word in success_keywords):
        print("✅ Critic: The report is great! We're done.")
        return "end"
    elif state.get('revision_count', 0) >= max_limit: 
        print(f"⚠️ You've reached your {max_limit} revision limit. I'm returning the best version.")
        return "end"
    else:
        print(f"🔄 Critic: Revisions required ({state['revision_count']}/{max_limit}). Returning to Researcher...")
        return "continue"

workflow = StateGraph(AgentState)
workflow.add_node("researcher", research_node)
workflow.add_node("critic", critic_node)
workflow.set_entry_point("researcher")
workflow.add_edge("researcher", "critic")
workflow.add_conditional_edges(
    "critic",
    should_continue,
    {
        "continue": "researcher",
        "end": END
    }
)
app = workflow.compile()
