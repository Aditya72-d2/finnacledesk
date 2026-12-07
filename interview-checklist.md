# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.My architecture separates the frontend, server, handle() function, agent, tools and Gemini client to maintain modularity, easier debugging and maintainability.
2.I use policy-based retrieval, validate cited rule IDs against retrieved rules, and evaluate responses using test cases; however, this does not guarantee every statement is correct.
4.I use the regex r"\b[A-Z]+-\d{3}\b" and dict.fromkeys() to extract unique IDs while preserving their order.
5.Each rule is extracted with its rule ID, title and text, excluding the heading from the text content.
6.Each rule is extracted with its rule ID, title and text, excluding the heading from the text content.
7.
8. We implement the Gemini Api Key  and tracing . and also build RAG Based rule protocols using chroma 


For Each Question of 3a:
1.My architecture separates the frontend, server, handle() function, agent, tools and Gemini client to maintain modularity, easier debugging and maintainability.In 3a we implement  MCP protocol for communication the too request and result ,MCP server.
. claim the tools for request.I use policy-based retrieval, validate cited rule IDs against retrieved rules, and evaluate responses using test cases; however, this does not guarantee every statement is correct.
4.
3. The claime tool dont allow to different II
.D , filttering of that id is enforced Each rule is extracted with its rule ID, title and text, excluding the heading from the text content.
6
7.
8.: I implemented the get_my_expense_claims MCP tool. It obtains the employee identity from trusted request metadata, filters claims to that employee, sorts them by expense date, and returns the claim records as JSON.


For Each Question of 3b:
1.The user message passes through the server and handle(), which checks the guard before calling the LangGraph agent. The agent interacts with MCP tools and returns the final answer; separate components make the system modular and easier to maintain.
3.It cannot access another employee's expense claims. The guard rejects other employees' staff IDs before any AI call, the claims tool uses trusted employee metadata, and the agent stops after four AI calls.
3. The claime tool dont allow to different II
.D , filttering of that id is enforced Each rule is extracted with its rule ID, title and text, excluding the heading from the text content.
6.It cannot access another employee's expense claims. The guard rejects other employees' staff IDs before any AI call, the claims tool uses trusted employee metadata, and the agent stops after four AI calls.
8.:It cannot access another employee's expense claims. The guard rejects other employees' staff IDs before any AI call, the claims tool uses trusted employee metadata, and the agent stops after four AI calls.

For Each Question of 4:
3. What is the agent not allowed to do, and how is that enforced?
The AI can extract receipt details but cannot make financial approval decisions. Python's decide_claim() enforces FIN-001, FIN-003 and FIN-008, while managers handle claims requiring manual review.
6. Which data structure or algorithm does your system rely on, and why?
We use a Python set of tuples for duplicate detection using normalized vendor names and expense dates, giving O(1) average lookup time. We also use dictionaries and date arithmetic for rule evaluation.
7. What does one answer cost, and how slow is it?
Gemini API calls contribute to token cost and latency, while decide_claim() runs locally without additional AI API cost. Exact cost and response time are measured using token usage and LangSmith traces.
8. What did you build, and how did you work?
In Module 4, I implemented decide_claim() in claim_rules.py to evaluate meal limits, expense dates and duplicates using deterministic Python logic. I used Kiro for planning, implementation assistance and debugging, and verified the result through automated and end-to-end tests.


For Each Question of 5:
3.The agent cannot bypass authorization, access employee IDs, exceed four tool calls, or make final decisions independently. These restrictions are enforced through tool validation, application rules, deterministic decision logic, and signed, expiring manager approval links.
6.The system uses SQLite relational tables and indexed lookups for claim storage, HMAC-SHA256 for secure approval links, and deterministic rule-based logic for claim decisions. These provide reliable storage, tamper detection, and predictable decisions.
8.I built FinnacleDesk incrementally across six modules, from Gemini integration and handbook-based answers to claims processing, rule-based decisions, manager approvals, and CI evaluations. I used Git tags to track milestones, followed the G.U.I.D.E. workflow with Kiro, reviewed its recommendations, and verified changes through automated tests rather than blindly accepting AI-generated code

For Each Question of 6:
Q1. Architecture: Module 6 adds replayable evaluation scenarios to test agent behaviour without changing the main application architecture.

Q2. Accuracy: I verify answers against expected results using evals. All 14 evaluations passed, with 0% hallucination across 5 answer cases.

Q7. Cost and speed: The evaluation cost was approximately $0.0090 total, with a median latency of 3.73 seconds across 12 Gemini cases.

Q8. What did you build and how? I added normal and hidden-instruction evaluation cases, ran automated tests, and documented results. All 14 evaluations and 62 overall tests passed.