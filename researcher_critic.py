import os
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from memory_module import save_to_memory, search_memory, get_memory_stats, is_url_visited
from pydantic import BaseModel, Field
from typing import List
import re

load_dotenv()

class SearchQueries(BaseModel):
    queries: List[str] = Field(description="List of 3 precise queries")

model = ChatOpenAI(model="gpt-4o-mini", temperature=0, max_retries=0)
search = TavilySearchResults(
    max_results=2, # 2 results for each question
    include_generated_answer=False, 
    include_raw_content=False,      
    search_depth="advanced"
) 
parser = PydanticOutputParser(pydantic_object=SearchQueries)


planner_prompt = ChatPromptTemplate.from_messages([
    ("system", "Break down the topic into 3 specific search engine queries.\n{format_instructions}"),
    ("user", "{topic}")
])

planner_chain = planner_prompt | model | parser

def run_deep_research(topic: str, language: str, feedback: str = None, prev_report: str = None, depth: int = 3):
    
    from langchain_community.tools.tavily_search import TavilySearchResults
    
    dynamic_search = TavilySearchResults(
        max_results=depth,  
        include_generated_answer=False,
        include_raw_content=False,
        search_depth="advanced" if depth > 5 else "basic" # above 5 results we turn on Advanced mode
    )
    
    print(f"🔍 Checking database status...")
    get_memory_stats() 
    print(f"🧠 I'm checking if I already know something about: {topic}...")
    
    local_knowledge = search_memory(topic)
    all_context = ""
    
    if local_knowledge:
        print("💡 I found something in my memory! I'll use it as a base.")
        all_context = local_knowledge 
    else:
        print("🌐 I don't remember anything, I have to search the internet...")
        all_context = ""

    # RESEARCH IN TAVILY
    print(f"\n🚀 I am starting research for: {topic}")
    plan = planner_chain.invoke({
        "topic": topic, 
        "format_instructions": parser.get_format_instructions()
    })
    
    new_data_found = ""
    successful_fetches = 0

    for i, query in enumerate(plan.queries, 1):
        print(f"🔍 [{i}/3] I'm searching online (depth: {depth}): {query}...")
        try:
            results = dynamic_search.invoke(query)
            
            # DIAGNOSTIC DISC
            if isinstance(results, str) and ("HTTPError" in results or "432" in results):
                print(f"❌ Tavily API Error (Limit Reached or Blocked).")
                continue 
            
            if not results:
                print("⚠️ Tavily returned an empty response. Check the key in the .env file!")
                continue
                
            if isinstance(results, str):
                try:
                    results = json.loads(results)
                except Exception as e:
                    print(f"⚠️ Tavily didn't return JSON. Raw response: {repr(results)[:150]}")
                    results = [{"url": "missing_link", "content": results}]
            
            if isinstance(results, list):
                for res in results:
                    content = ""
                    url = ""
                    
                    # The result is a dictionary (Standard)
                    if isinstance(res, dict):
                        content = res.get('content', '') or res.get('snippet', '')
                        url = res.get('url', '') or res.get('link', '')
                        
                    # The result is a LangChain Document object (Newer versions)
                    elif hasattr(res, 'page_content'): 
                        content = res.page_content
                        url = res.metadata.get('source', '') if res.metadata else ''
                    
                    if url and "tavily.com" in url:
                        """Tavily link technical filtering (when no tokens)"""
                        url = ""
                        
                    if url and is_url_visited(url):
                        """DUPLICATE BLOCKING AND MEMORY DOWNLOADING"""
                        print(f"♻️ Skipping scraping: {url} (Already visited)")
                        cached_content = search_memory(url, k=1)
                        if cached_content:
                            all_context += f"\n[FROM MEMORY] --- SOURCE_URL: {url} ---\n{cached_content}\n\n"
                            successful_fetches += 1
                        continue 

                    if content and len(content) > 50:
                        all_context += f"\n--- SOURCE_URL: {url} ---\nCONTENTS: {content}\n\n"
                        successful_fetches += 1
                        save_to_memory(content, url)
       

        except Exception as e:
            print(f"⚠️ Error while calling search engine:{e}")
                        
    if successful_fetches == 0 and not all_context:
        """SECURITY: If no data could be downloaded"""
        all_context = (
            """NOTE: Could not retrieve detailed data from search results (HTTP Errors/Page Blocking).
            Prepare a report based on your general knowledge of this topic, 
            noting at the beginning that access to the latest internet sources was currently limited."""
        )

    print("🧠 I analyze the collected data and write a report...")
    
    main_prompt=f"""
    You are an Expert in Data Analysis and Business Strategy. Your task is to create a 
    substantively rigorous and transparent report based on the provided research.

    ### REPORT OBJECTIVE
    To provide an objective, evidence-based analysis regarding the topic: {topic}.

    ### REPORT STRUCTURE (REQUIRED)
    1. **Executive Summary:** 3-4 sentences of key findings and conclusions.
    2. **Key Performance Indicators & Facts (KPIs):** A summary of the most important numbers and facts presented in a table or a bulleted list.
    3. **Detailed Analysis and Trends:** An in-depth exploration of the data, organized into logical sections.
    4. **Perspectives and Implications:** What does this data mean in a broader context or for the future?
    5. **Specific Recommendations:** Practical, actionable conclusions derived from the analysis.
    6. **Bibliography and Sources:** A complete list of all materials provided at the very bottom for full credibility.

    ### QUALITY GUIDELINES
    - **Be Specific:** Avoid vague adjectives like "large" or "significant." Use precise numbers, percentages, and hard data.
    - **Tone:** Professional, objective, and analytical.
    - **Formatting:** Use bold text for key phrases and bulleted lists to ensure the report is easily scannable.
    - **Objectivity:** If conflicting data exists, present both perspectives neutrally.

    ### WHAT TO AVOID (NEGATIVE CONSTRAINTS)
    - "Fluff," empty buzzwords, and marketing-style language.
    - Speculation not supported by the provided sources.
    - Passive voice (e.g., use "Analysis indicates" instead of "It was indicated").

    ### SOURCES SECTION
    This is the foundation of your work. Every key piece of information must have a reference to its source. 
    At the very bottom of the report, create a "Sources" section where you list all documents, 
    websites, or studies used during the process.

    DATA: {{all_context}}
    TOPIC: {{topic}}
    LANGUAGE: {{language}}

    VERY IMPORTANT: The entire report must be written in: {{language}}. Titles like "Executive Summary",
    "Key Performance Indicators & Facts (KPIs)", "Detailed Analysis and Trends", "Perspectives and Implications", "Specific Recommendations", "Bibliography and Sources" too in {{language}}.
    """
        
    report_prompt = ChatPromptTemplate.from_template(main_prompt)
        
    if feedback and prev_report:
        print("📝 I am preparing a revised version of the report based on the critic's comments...")
        
        system_msg = f"""
        You are an Expert Editor-in-Chief and Senior Business Analyst. 
        Your mission is to transform a draft report into a flawless, high-stakes professional product that meets the highest market standards.

        ### OPERATIONAL RULES:
        1. **Criticism Priority:** You MUST address EVERY point listed in the "CRITIC FEEDBACK" section. If the critic identifies missing data, find it in the "NEW DATA." If the style is too informal, elevate it.
        2. **Knowledge Integration:** Seamlessly weave "NEW DATA" into the existing structure. Do not simply append it to the end; ensure a logical and fluid narrative.
        3. **Evolution, Not Revolution:** Preserve the strong elements of the "PREVIOUS REPORT VERSION" while ruthlessly removing any sections the critic deemed redundant, vague, or incorrect.
        4. **Source Verification:** Ensure every new fact or figure has a corresponding citation in the bibliography at the bottom.

        ### FINAL STRUCTURE (MANDATORY):
        - **Executive Summary:** Condensed, high-impact, and results-oriented (the "Bottom Line Up Front").
        - **KPIs & Data Tables:** A clear, scannable presentation of key metrics and figures.
        - **Deep Dive (Analysis):** In-depth exploration of trends, correlations, and underlying drivers.
        - **Strategic Recommendations:** Actionable, evidence-based steps for stakeholders.
        - **Sources & Bibliography:** A complete and credible list of all referenced materials.

        ### STYLISTIC GUIDELINES:
        - **Impactful Language:** Use professional, benefit-oriented phrasing (e.g., "Achieved a 15% cost reduction" instead of "Costs went down").
        - **Fact Rigidity:** Eliminate any AI hallucinations. Rely strictly on the provided context.
        - **Markdown Precision:** Use bolding, tables, and lists to ensure the report is presentation-ready and easy to digest.

        ---
        ### INPUT DATA FOR PROCESSING:

        **CRITIC FEEDBACK (Mandatory compliance):**
        {{feedback}}

        **PREVIOUS REPORT VERSION:**
        {{prev_report}}

        **NEW DATA TO INTEGRATE (Context):**
        {{all_context}}

        **LANGUAGE:** {{language}}

        **VERY IMPORTANT:** The final refined report must be written entirely in: {{language}}."""
        
        user_msg = "Write a completely new, improved version of the report on: {topic} in {language}."
    else:
        system_msg = main_prompt
        user_msg = "Data: {all_context}\n\nSubject: {topic}\nLanguage: {language}"

    final_prompt = ChatPromptTemplate.from_messages([
        ("system", system_msg),
        ("user", user_msg)
    ])
    
    response = model.invoke(final_prompt.invoke({
        "all_context": all_context,
        "topic": topic,
        "language": language,
        "feedback": feedback if feedback else "",
        "prev_report": prev_report if prev_report else ""
    }))
    
    return response.content
       

def evaluate_report(report_content: str, rygor: str = "Standard", language: str = "Polski"):
    print(f"⚖️ The critic ({rygor}) analyzes the report for quality...")
    
    rygor_map = {
        "Easy-going": """
        ### ROLE: Benevolent Reader / Knowledge Enthusiast
        Your task is to evaluate the report based on its overall informative value and readability.
        
        **EVALUATION CRITERIA:**
        - Is the text engaging and easy to comprehend?
        - Is the overall thesis or main point of the report clear?
        - Does the formatting allow for quick visual scanning?

        **YOUR GOAL:** Be lenient. If the report provides valuable information in an accessible form, give a POSITIVE rating. Focus on the strengths; suggest improvements only if the text is completely unintelligible.
        the response is to be returned, "POSITIVE" when the critic accepts the report, and "NEGATIVE" when he does not accept the report
        """,

        "Standard": """
            ### ROLE: Professional Business Editor
            Your task is to ensure a good, solid standard for the document without being overly pedantic.
            
            **EVALUATION CRITERIA:**
            - **Structure:** Does the report have a logical flow, including an introduction/summary, main analysis, and conclusions?
            - **Sources:** Is there a visible bibliography or a list of sources at the bottom?
            - **Language:** Is the tone generally professional and objective?
            - **Logic:** Does the report make sense based on the provided context?

            **YOUR GOAL:** Aim for a balanced assessment. Give a POSITIVE rating if the report covers the topic well, includes sources at the bottom, and maintains a clear structure. Minor flaws, slightly different section names, or missing minor details are acceptable. Give a NEGATIVE rating ONLY if the report is fundamentally flawed (e.g., it completely lacks a sources section, is highly unprofessional, or entirely misses the main topic).
            the response is to be returned, "POSITIVE" when the critic accepts the report, and "NEGATIVE" when he does not accept the report
        """,

        "Demanding": """
            ### ROLE: Scientific Auditor / Stern Academic Professor
            Your task is to perform a ruthless evidentiary and substantive verification.
            
            **EVALUATION CRITERIA:**
            - **Precision:** Flag every use of vague adjectives (e.g., "many," "often," "significant") instead of hard numerical data and dates.
            - **Evidence:** Every single fact MUST have a precise source. A missing link or reference is a critical failure.
            - **Depth:** Does the analysis address root causes, or does it merely scratch the surface?
            - **Skepticism:** Look for logical gaps and unsupported speculations.

            **YOUR GOAL:** Be ruthless. Look for the smallest flaws. Give a POSITIVE  rating ONLY if the report is substantively "bulletproof" and contains zero redundant sentences.
            the response is to be returned, "POSITIVE" when the critic accepts the report, and "NEGATIVE" when he does not accept the report
            """
    }
    
    instrukcja = rygor_map.get(rygor, rygor_map["Standard"])
    
    lang_map = {
        "Polish": {"pos": "POZYTYWNA", "neg": "NEGATYWNA", "label": "OCENA", "notes": "UWAGI"},
        "English": {"pos": "POSITIVE", "neg": "NEGATIVE", "label": "RATING", "notes": "NOTES"},
        "German": {"pos": "POSITIV", "neg": "NEGATIV", "label": "BEWERTUNG", "notes": "BEMERKUNGEN"}
    }
    
    terms = lang_map.get(language, lang_map["Polish"])

    critic_prompt = ChatPromptTemplate.from_template("""
    {instrukcja}
    
    Proceed with a critical evaluation of the report, acting in accordance with your previously defined role. 
    Your analysis must be precise, objective, and formulated in the following language: {language}.

    ### YOUR QUALITY FILTERS (KPIs):
    1. **Data Precision:** Does the report contain specific numbers, statistics, dates, and metrics? Do not accept generalities or vague statements.
    2. **Credibility (Traceability):** Is every key assertion supported by an active source link or a formal bibliography?
    3. **Comprehensiveness (Scope):** Has the topic been thoroughly explored, or have significant aspects of the analyzed issue been overlooked?

    ---
    ### REPORT FOR VERIFICATION:
    {report}

    ---
    ### STRICT RESPONSE FORMAT:
    You must respond EXCLUSIVELY according to the template below. Do not add introductions, conversational fillers, or comments outside of this format.

    {label}: [{pos}/{neg}]
    {notes}: [IMPORTANT! Your professional, concise opinion and a list of deficiencies in the following language: {language}]
    """)
    
    evaluation = model.invoke(critic_prompt.invoke({
        "instrukcja": instrukcja, 
        "report": report_content,
        "language": language,
        "label": terms["label"],
        "pos": terms["pos"],
        "neg": terms["neg"],
        "notes": terms["notes"]
    }))
    return evaluation.content