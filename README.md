## Deep Investigator AI

Deep Investigator AI to zaawansowany, wielowezlowy agent AI (Agentic Workflow) zaprojektowany do automatyzacji glebokiego researchu w internecie. 
Aplikacja nie tylko wyszukuje informacje, ale poddaje je krytycznej ocenie i poprawia wlasne bledy w zamknietej petli, symulujac prace prawdziwego analityka i redaktora.

## Glowne funkcjonalnosci

- **Agentic Loop (LangGraph):** Inteligentna petla wspolpracy miedzy dwoma agentami. *Researcher* (tworca) i *Critic* (audytor) wspolpracuja, dopoki raport nie osiagnie pozadanego rygoru ("Easy-going", "Standard", "Demanding").
- **Feedback-Driven Self-Correction:** System nie tylko ocenia, ale i instruuje. Researcher otrzymuje od Krytyka liste konkretnych punktow do poprawy, co gwarantuje staly wzrost jakosci dokumentu.
- **Hybrid RAG & Vector Memory (ChromaDB):** System buduje lokalna baze wiedzy. Przed kazdym wyszukiwaniem sprawdza, czy dane zrodlo (URL) nie zostalo juz zindeksowane, co minimalizuje koszty API i drastycznie przyspiesza prace.
- **Smart Search (Tavily API):** Wielowatkowe przeszukiwanie internetu z mozliwoscia regulacji glebokosci researchu i gleboka analiza tresci, a nie tylko naglowkow.
- **Automatyczny sklad PDF:** Zaawansowany modul generowania raportow obslugujacy polskie znaki (Roboto), automatyczne formatowanie tekstu i profesjonalna strukture dokumentu.
- **Multilingual Support:** Mozliwosc generowania profesjonalnych analiz w roznych jezykach, niezaleznie od jezyka zrodlowego znalezionych informacji.

## Architektura Systemu

1. **User Input:** Uzytkownik definiuje temat, jezyk, glebokosc researchu i rygor krytyka (Streamlit).
2. **Planner:** LLM rozbija temat na 3 wysoce precyzyjne zapytania do wyszukiwarki.
3. **Memory Check:** System weryfikuje adresy URL. Duplikaty sa pobierane z ChromaDB. Nowe linki sa scrapowane i wektoryzowane.
4. **Drafting (Researcher):** Synteza zebranych danych i wygenerowanie wersji roboczej raportu.
5. **Evaluation (Critic):** Ocena merytoryczna raportu.
6. **Decision (Edge Node):** Jesli raport zostanie odrzucony (i nie osiagnieto limitu iteracji), proces wraca do kroku 4 z uwagami od Krytyka.

## Instalacja i konfiguracja

1. Sklonuj repozytorium i przejdz do folderu projektu.
2. Zainstaluj wymagane biblioteki
3. Utworz plik o nazwie `.env` w glownym katalogu projektu.
4. Uzupelnij plik `.env` wlasnymi kluczami API:
   `OPENAI_API_KEY=twoj_klucz_openai`
   `TAVILY_API_KEY=twoj_klucz_tavily`
5. Uruchom aplikacje:
   `streamlit run app.py`
   
   
## Deep Investigator AI   

Deep Investigator AI is an advanced, multi-agent system (Agentic Workflow) designed to automate comprehensive web research. 
The application goes beyond simple information retrieval by performing critical analysis and self-correcting through an iterative closed-loop process, 
emulating the workflow of a professional analyst and editor.

## Key Features

- **Agentic Loop (LangGraph):** An intelligent collaboration framework between two specialized agents. The *Researcher* (content creator) and the *Critic* (auditor) work together until the report meets a predefined level of rigor ("Easy-going," "Standard," or "Demanding").
- **Feedback-Driven Self-Correction:** The system provides actionable instructions rather than just scoring. The Researcher receives specific feedback points from the Critic, ensuring continuous refinement of the final document.
- **Hybrid RAG & Vector Memory (ChromaDB):** Features a persistent local knowledge base. The system verifies if a source (URL) has already been indexed before searching, significantly reducing API costs and latency.
- **Smart Search (Tavily API):** Multi-threaded web searching with adjustable research depth and full-text content analysis (beyond simple metadata/headers).
- **Automated PDF Synthesis:** An integrated module for generating professional reports with support for multilingual fonts (Roboto), dynamic formatting, and structured layouts.
- **Multilingual Support:** Capable of generating professional-grade analyses in multiple languages, independent of the language of the source material.

## System Architecture

1. **User Input:** User defines the topic, language, research depth, and critic's rigor level via a Streamlit interface.
2. **Planner:** An LLM decomposes the topic into three high-precision search queries.
3. **Memory Check:** The system verifies URLs. Existing data is retrieved from ChromaDB; new links are scraped, vectorized, and stored.
4. **Drafting (Researcher):** Synthesis of gathered data into an initial draft report.
5. **Evaluation (Critic):** Comprehensive merit-based evaluation of the report.
6. **Decision (Edge Node):** If the report is rejected (and the iteration limit is not reached), the process returns to the drafting stage with specific feedback from the Critic.

## Installation & Configuration

1. Clone the repository and navigate to the project directory.
2. Install the required dependencies
3. Create a `.env` file in the root directory.
4. Configure your API keys in the `.env` file:
   `OPENAI_API_KEY=your_openai_key`
   `TAVILY_API_KEY=your_tavily_key`
5. Launch the application:
   `streamlit run app.py`
   

## Autor
**Julia Knopik**
GitHub: [@juliaknopik](https://github.com/juliaknopik)
