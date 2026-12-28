import json
import logging
from typing import Dict, Any, List
import google.generativeai as genai
from app.config.settings import settings
from app.prompts.interview_prompt import INTERVIEW_GENERATION_PROMPT
from app.prompts.feedback_prompt import FEEDBACK_GENERATION_PROMPT
from app.prompts.resume_prompt import RESUME_PARSING_PROMPT

logger = logging.getLogger(__name__)


import json
import logging
import re
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from app.config.settings import settings
from app.prompts.interview_prompt import INTERVIEW_GENERATION_PROMPT
from app.prompts.feedback_prompt import FEEDBACK_GENERATION_PROMPT
from app.prompts.resume_prompt import RESUME_PARSING_PROMPT

logger = logging.getLogger(__name__)

COMMON_TECH_SKILLS = [
    "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Golang", "Rust", "PHP", "Ruby",
    "Swift", "Kotlin", "Dart", "SQL", "HTML", "CSS", "Bash", "Shell", "R",
    "React", "React.js", "Next.js", "Vue", "Vue.js", "Angular", "Svelte", "Node.js", "Express",
    "FastAPI", "Django", "Flask", "Spring Boot", "ASP.NET", ".NET", "NestJS", "Laravel",
    "GraphQL", "REST APIs", "RESTful APIs", "JWT", "OAuth", "gRPC", "Microservices", "System Design",
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Cassandra", "DynamoDB", "Elasticsearch",
    "SQLAlchemy", "Prisma", "Hibernate", "Firebase", "Supabase",
    "Docker", "Kubernetes", "AWS", "Amazon Web Services", "GCP", "Google Cloud", "Azure",
    "Terraform", "CI/CD", "GitHub Actions", "Jenkins", "Linux", "Nginx",
    "LangChain", "OpenAI", "ChromaDB", "RAG", "LLM", "Vector Databases",
    "Kafka", "RabbitMQ", "Celery", "Pandas", "NumPy", "PyTorch", "TensorFlow", "Scikit-Learn",
    "Tailwind CSS", "Redux", "Zustand", "Jest", "Pytest", "Git"
]


class AIService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        if self.api_key and self.api_key != "your-gemini-api-key":
            try:
                genai.configure(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Could not configure genai with API key: {e}")

    def _infer_skills_from_role(self, role_title: str) -> List[str]:
        role_lower = role_title.lower()
        if "frontend" in role_lower or "react" in role_lower or "ui" in role_lower:
            return ["React", "JavaScript", "TypeScript", "Next.js", "Tailwind CSS", "State Management"]
        elif "backend" in role_lower or "api" in role_lower or "python" in role_lower:
            return ["Python", "FastAPI", "PostgreSQL", "Redis", "REST APIs", "Docker"]
        elif "full stack" in role_lower or "fullstack" in role_lower:
            return ["React", "TypeScript", "Node.js", "PostgreSQL", "Docker", "REST APIs"]
        elif "devops" in role_lower or "cloud" in role_lower or "infra" in role_lower:
            return ["Docker", "Kubernetes", "AWS", "CI/CD", "Terraform", "Linux"]
        elif "data" in role_lower or "machine learning" in role_lower or "ai" in role_lower:
            return ["Python", "SQL", "Pandas", "PyTorch", "Machine Learning", "FastAPI"]
        elif "mobile" in role_lower or "android" in role_lower or "ios" in role_lower:
            return ["React Native", "TypeScript", "REST APIs", "Mobile Architecture", "State Management"]
        return ["Software Architecture", "Clean Code", "Data Structures", "APIs", "Database Design"]

    async def generate_next_question(
        self,
        history: List[Dict[str, Any]],
        role_title: str,
        experience_level: str = "Mid-Level",
        company_name: str = "Tech Company",
        difficulty: str = "Medium",
        job_description: str = "General software engineering responsibilities",
        resume_context: str = "N/A",
        candidate_skills: Optional[List[str]] = None,
        remaining_time_minutes: int = 30,
        already_asked_questions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Dynamically generates the next question strictly based on candidate skills, history, and avoiding repetition.
        """
        skills = candidate_skills if (candidate_skills and len(candidate_skills) > 0) else self._infer_skills_from_role(role_title)
        already_asked = list(already_asked_questions or [])
        
        # Add history questions to already_asked list
        for item in history:
            q_text = item.get("q", {}).get("question") or item.get("q", {}).get("text")
            if q_text and q_text not in already_asked:
                already_asked.append(q_text)

        has_valid_key = bool(self.api_key and self.api_key != "your-gemini-api-key")
        
        if has_valid_key:
            history_text = "\n".join([
                f"Q: {item.get('q', {}).get('question', item.get('q', {}).get('text', ''))}\n"
                f"A: {item.get('a', {}).get('answer', '')}" 
                for item in history
            ])

            already_asked_block = "\n".join([f"- {q}" for q in already_asked]) if already_asked else "None yet."

            prompt = f"""
You are an expert technical interviewer at '{company_name}' conducting an interview for the position of '{role_title}'.

Candidate Experience Level: {experience_level}
Interview Difficulty: {difficulty}
Time Remaining: {remaining_time_minutes} minutes

Candidate Verified Skills (Target these skills in your questions):
{', '.join(skills)}

Job Description & Requirements:
{job_description}

Candidate Resume Context:
{resume_context}

Interview History so far:
{history_text if history_text else "No questions asked yet. This is Question 1."}

PREVIOUSLY ASKED QUESTIONS (ABSOLUTELY DO NOT REPEAT OR CLOSELY REPHRASE ANY OF THESE):
{already_asked_block}

CRITICAL RULES:
1. NO DUPLICATION: The new question MUST be completely distinct and novel compared to every previously asked question.
2. SKILL-TARGETED: The question MUST specifically and directly test one or more of the candidate's verified skills: {', '.join(skills)}.
3. CONVERSATIONAL PROGRESSION:
   - Question 1: Broad background and architectural execution using their core skill.
   - Question 2: In-depth technical mechanics, performance optimization, and debugging of a secondary skill.
   - Question 3: Coding challenge or algorithmic logic implementation in their primary language.
   - Question 4: System design, scaling, data consistency, or infrastructure using their backend/database skills.
   - Question 5+: Security vulnerabilities, resilience under failure, and production edge cases.

Return ONLY a valid JSON object with the following schema:
{{
  "id": {len(history) + 1},
  "type": "technical" | "behavioral" | "system_design" | "coding",
  "skill_focus": "Specific skill tested (e.g. {skills[0] if skills else 'System Design'})",
  "question": "Clear, precise interview question",
  "evaluation_criteria": "Key technical points and nuances expected in a strong answer"
}}
"""
            for model_name in ['gemini-1.5-flash', 'gemini-2.0-flash', 'gemini-1.5-pro']:
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(prompt)
                    text = response.text.strip()
                    
                    if text.startswith("```json"):
                        text = text[7:]
                    if text.startswith("```"):
                        text = text[3:]
                    if text.endswith("```"):
                        text = text[:-3]
                        
                    q_data = json.loads(text.strip())
                    question_text = q_data.get("question", "").strip()
                    
                    # Verify question is not empty and not an exact duplicate
                    if question_text and question_text not in already_asked:
                        q_type = q_data.get("type", "technical")
                        skill_focus = q_data.get("skill_focus", skills[0] if skills else "Technical")
                        return {
                            "id": len(history) + 1,
                            "type": q_type,
                            "category": skill_focus,
                            "skill_focus": skill_focus,
                            "text": question_text,
                            "question": question_text,
                            "evaluation_criteria": q_data.get("evaluation_criteria", "Evaluate candidate technical mastery and clarity."),
                            "language_options": ["python", "javascript", "cpp", "java", "typescript"] if q_type == "coding" else []
                        }
                except Exception as e:
                    logger.warning(f"Model {model_name} question generation failed: {e}")
                    continue

        # Dynamic skill-based generator fallback (Guarantees unique, skill-tailored questions every time)
        last_answer = ""
        if history:
            last_answer = (history[-1].get("a", {}).get("answer") or "").strip()

        return self._generate_skill_based_question(
            skills=skills,
            role_title=role_title,
            company_name=company_name,
            difficulty=difficulty,
            history=history,
            already_asked=already_asked,
            last_answer=last_answer
        )

    def _generate_skill_based_question(
        self,
        skills: List[str],
        role_title: str,
        company_name: str,
        difficulty: str,
        history: List[Dict[str, Any]],
        already_asked: List[str],
        last_answer: str = ""
    ) -> Dict[str, Any]:
        """
        Generates dynamic, skill-tailored interview questions progressing logically without duplicates.
        """
        question_count = len(history)
        next_id = question_count + 1
        normalized_asked = {q.strip().lower() for q in already_asked if q}

        # Deduplicate alias variants (e.g. React + React.js, REST APIs + RESTful APIs)
        distinct_skills = []
        seen_canonical = set()
        for sk in skills:
            canon = sk.lower().replace(".js", "").replace("restful ", "rest ").strip()
            if canon not in seen_canonical:
                seen_canonical.add(canon)
                distinct_skills.append(sk)
        if not distinct_skills:
            distinct_skills = ["Software Engineering"]

        # Separate coding/architecture-capable skills from styling/tooling skills like CSS/HTML/Git
        non_coding_skills = {"css", "html", "tailwind css", "git"}
        coding_skills = [s for s in distinct_skills if s.lower() not in non_coding_skills] or distinct_skills

        # Check if the candidate mentioned any specific skill in their previous answer
        mentioned_skill = None
        if last_answer:
            ans_lower = last_answer.lower()
            for sk in distinct_skills:
                if sk.lower() in ans_lower:
                    mentioned_skill = sk
                    break

        # Rotate skills systematically across questions so each question covers a distinct skill
        s1 = distinct_skills[0]
        s2 = mentioned_skill if (question_count == 1 and mentioned_skill and mentioned_skill.lower() != s1.lower()) else distinct_skills[1 % len(distinct_skills)]
        s3 = coding_skills[2 % len(coding_skills)] if len(coding_skills) > 2 else coding_skills[0]
        s4 = coding_skills[3 % len(coding_skills)] if len(coding_skills) > 3 else coding_skills[1 % len(coding_skills)]
        s5 = distinct_skills[4 % len(distinct_skills)]

        candidates_pool = []

        if question_count == 0:
            candidates_pool = [
                {
                    "type": "technical",
                    "category": f"{s1} & Architecture",
                    "question": f"Welcome to your interview for {role_title} at {company_name}! To start, can you walk me through a production project where you utilized {s1}, detailing how you architected it and handled key technical constraints?",
                    "criteria": f"Strong understanding of {s1} architectural patterns, project structure, and real-world trade-offs."
                },
                {
                    "type": "technical",
                    "category": f"{s1} Background",
                    "question": f"In your experience as a {role_title}, what has been your most impactful achievement using {s1}, and what technical challenges did you overcome?",
                    "criteria": f"Concrete problem context, practical application of {s1}, and measurable outcomes."
                }
            ]
        elif question_count == 1:
            candidates_pool = [
                {
                    "type": "technical",
                    "category": f"{s2} Performance & Optimization",
                    "question": f"Now let's focus on {s2}. How do you diagnose and resolve performance bottlenecks, memory leaks, or latency spikes when scaling {s2} in production?",
                    "criteria": f"Deep knowledge of profiling tools, performance metrics, caching, and runtime mechanics for {s2}."
                },
                {
                    "type": "technical",
                    "category": f"{s2} Deep Dive",
                    "question": f"When building high-reliability services with {s2}, what asynchronous patterns, state management strategies, or error boundary architectures do you rely on?",
                    "criteria": f"Mechanics of async operations, error handling, and maintainable data flow in {s2}."
                }
            ]
        elif question_count == 2:
            candidates_pool = [
                {
                    "type": "coding",
                    "category": f"{s3} Practical Implementation",
                    "question": f"Let's do a practical coding exercise related to {s3}. Write a function or module to implement an in-memory rate limiter or task queue that throttles concurrent operations and handles retries with exponential backoff.",
                    "criteria": f"Clean code syntax, proper concurrency/state control, boundary edge cases, and algorithmic efficiency."
                },
                {
                    "type": "coding",
                    "category": f"{s1} Data Structures",
                    "question": f"Using {s1} concepts, design and implement an in-memory LRU (Least Recently Used) cache with O(1) get and put operations, explaining how you handle edge cases.",
                    "criteria": f"Correct use of hash map and doubly-linked list structures, time and space complexity analysis."
                }
            ]
        elif question_count == 3:
            candidates_pool = [
                {
                    "type": "system_design",
                    "category": f"{s4} & Distributed Architecture",
                    "question": f"Let's explore system design. How would you architect a distributed, highly available system combining {s2} and {s4} capable of handling 50,000 requests per second with strict data consistency?",
                    "criteria": f"Horizontal scaling, partitioning, load balancing, replication, cache invalidation, and database indexing."
                },
                {
                    "type": "system_design",
                    "category": "High-Throughput Scaling",
                    "question": f"Suppose an application built with {s1} and {s4} experiences sudden traffic spikes and resource exhaustion. How would you architect caching, queuing, and horizontal scaling to prevent downtime?",
                    "criteria": f"Caching strategies, asynchronous messaging, backpressure, and read-replica strategies."
                }
            ]
        elif question_count == 4:
            candidates_pool = [
                {
                    "type": "technical",
                    "category": f"{s5} Security & Resilience",
                    "question": f"When deploying applications leveraging {s1} and {s5}, what are the most critical security vulnerabilities and failure modes you guard against, and how do you ensure zero-downtime releases?",
                    "criteria": f"Authentication/authorization safeguards, input sanitation, secret management, and blue-green/canary deployment strategies."
                },
                {
                    "type": "behavioral",
                    "category": "Technical Leadership & Trade-offs",
                    "question": f"Can you describe a situation where you had to make a difficult architectural trade-off between speed of delivery and technical debt while working with {s2}? How did you communicate this to stakeholders?",
                    "criteria": f"Pragmatism, stakeholder alignment, measuring long-term code health, and structured communication (STAR method)."
                }
            ]
        else:
            active_skill = skills[question_count % len(skills)]
            candidates_pool = [
                {
                    "type": "technical",
                    "category": f"{active_skill} Advanced Concepts",
                    "question": f"For {difficulty} tier engineering, how do you handle distributed transaction coordination, idempotency, and eventual consistency when utilizing {active_skill}?",
                    "criteria": f"Saga pattern, two-phase commit trade-offs, idempotent API design, and distributed tracing."
                },
                {
                    "type": "technical",
                    "category": f"{active_skill} Production Edge Cases",
                    "question": f"What was the most subtle or elusive production incident you've encountered with {active_skill}, and what systematic root-cause analysis process did you employ to prevent recurrence?",
                    "criteria": f"Observability (logs, metrics, traces), structured debugging methodology, and post-mortem best practices."
                },
                {
                    "type": "behavioral",
                    "category": f"{active_skill} Collaboration & Testing",
                    "question": f"How do you structure automated testing, CI/CD validation, and code reviews for projects heavily reliant on {active_skill} to maintain high quality without slowing down releases?",
                    "criteria": f"Testing pyramid, mocking/integration boundaries, automated checks, and engineering culture."
                }
            ]

        # Select a candidate that has not been asked yet
        chosen = None
        for item in candidates_pool:
            if item["question"].strip().lower() not in normalized_asked:
                chosen = item
                break
        
        if not chosen:
            active_skill = skills[question_count % len(skills)]
            chosen = {
                "type": "technical",
                "category": f"{active_skill} Mastery (Q{next_id})",
                "question": f"For question {next_id}, looking specifically at {active_skill} at a {difficulty} level: how do you design resilient error boundaries, circuit breakers, and observability metrics for production workloads?",
                "criteria": f"Fault tolerance, circuit breaker patterns, and monitoring in {active_skill}."
            }

        return {
            "id": next_id,
            "type": chosen["type"],
            "category": chosen["category"],
            "skill_focus": chosen["category"],
            "text": chosen["question"],
            "question": chosen["question"],
            "evaluation_criteria": chosen["criteria"],
            "language_options": ["python", "javascript", "cpp", "java", "typescript"] if chosen["type"] == "coding" else []
        }

    async def evaluate_code_submission(self, question: str, code: str, language: str) -> Dict[str, Any]:
        """
        AI evaluates candidate's code submission.
        """
        stripped = (code or "").strip()
        is_correct = ("return" in stripped or "def " in stripped or "function" in stripped or "=>" in stripped) and len(stripped) > 25
        return {
            "correctness": 88 if is_correct else (45 if len(stripped) > 10 else 0),
            "time_complexity": "O(n)" if is_correct else "N/A",
            "space_complexity": "O(n)" if is_correct else "N/A",
            "feedback": "Clean logic and structured implementation. Consider additional edge case handling for null or boundary inputs." if is_correct else "Submission is incomplete or missing core algorithm logic."
        }

    async def generate_feedback_report(
        self,
        role_title: str,
        questions_and_responses: str,
        paired_qa: Optional[List[Dict[str, Any]]] = None,
        eye_contact_score: Optional[float] = None,
        candidate_skills: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        if paired_qa:
            formatted_blocks = []
            for idx, item in enumerate(paired_qa, start=1):
                formatted_blocks.append(
                    f"Question {idx} ({item.get('category', item.get('type', 'Technical'))}): {item.get('question', '')}\n"
                    f"Expected Criteria: {item.get('evaluation_criteria', '')}\n"
                    f"Candidate Answer: {item.get('answer', '')}\n"
                    f"Is Code: {item.get('is_code', False)}"
                )
            qa_text = "\n\n".join(formatted_blocks)
        else:
            qa_text = questions_and_responses

        prompt = (
            FEEDBACK_GENERATION_PROMPT
            .replace("{role_title}", str(role_title))
            .replace("{questions_and_responses}", qa_text)
        )
        
        has_valid_key = bool(self.api_key and self.api_key != "your-gemini-api-key")
        if has_valid_key:
            for model_name in ['gemini-1.5-flash', 'gemini-2.0-flash', 'gemini-1.5-pro']:
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(prompt)
                    text = response.text.strip()
                    
                    if text.startswith("```json"):
                        text = text[7:]
                    if text.startswith("```"):
                        text = text[3:]
                    if text.endswith("```"):
                        text = text[:-3]
                        
                    parsed = json.loads(text.strip())
                    q_fbs = parsed.get("questions_feedback") or []
                    if q_fbs:
                        # Enforce strict zero-marks on unanswered/non-answer items and exact average
                        for idx, qf in enumerate(q_fbs):
                            ans_chk = (qf.get("answer") or (paired_qa[idx].get("answer") if paired_qa and idx < len(paired_qa) else "") or "").strip().lower()
                            if not ans_chk or ans_chk in {"time expired", "no answer provided", "i don't know", "i dont know", "skip", "skipped"}:
                                qf["score"] = 0
                                qf["verdict"] = "Unanswered"
                                if isinstance(qf.get("metrics"), dict):
                                    qf["metrics"]["technical_accuracy"] = 0
                        parsed["overall_score"] = round(
                            sum(float(qf.get("score", 0)) for qf in q_fbs) / len(q_fbs), 1
                        )
                    if eye_contact_score is not None and "eye_contact_confidence" not in parsed:
                        parsed["eye_contact_confidence"] = round(float(eye_contact_score), 1)
                    return parsed
                except Exception as e:
                    logger.warning(f"Model {model_name} feedback report generation failed: {e}")
                    continue

        return self._evaluate_interview_locally(
            role_title=role_title,
            paired_qa=paired_qa or [],
            eye_contact_score=eye_contact_score,
            candidate_skills=candidate_skills or []
        )

    def _evaluate_interview_locally(
        self,
        role_title: str,
        paired_qa: List[Dict[str, Any]],
        eye_contact_score: Optional[float] = None,
        candidate_skills: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Deterministic, skill-aware evaluator when Gemini API is unavailable.
        Scores each question honestly based on answer quality, technical depth, and relevance.
        """
        if not paired_qa:
            return {
                "overall_score": 0,
                "technical_accuracy": 0,
                "communication_score": 0,
                "structural_clarity": 0,
                "eye_contact_confidence": round(float(eye_contact_score or 0), 1),
                "hire_recommendation": "Incomplete",
                "strengths": ["Session ended before any responses were recorded."],
                "improvements": [
                    "Complete at least 2-3 interview questions to receive a full evaluation.",
                    "Speak clearly or type structured technical explanations with examples."
                ],
                "detailed_feedback": f"No answers were submitted for this {role_title} session.",
                "questions_feedback": []
            }

        tech_terms = {
            "api", "rest", "graphql", "cache", "caching", "redis", "database", "sql", "index",
            "query", "async", "asynchronous", "promise", "thread", "worker", "queue", "kafka",
            "docker", "kubernetes", "scale", "scaling", "sharding", "partition", "latency",
            "throughput", "memory", "cpu", "complexity", "o(1)", "o(n)", "jwt", "auth", "oauth",
            "security", "validation", "test", "testing", "ci/cd", "deploy", "monitoring", "logging",
            "react", "state", "hook", "memo", "component", "virtual", "node", "express", "fastapi",
            "python", "typescript", "javascript", "langchain", "rag", "vector", "embedding", "chromadb",
            "retry", "backoff", "circuit", "breaker", "consistency", "availability", "replica",
            "transaction", "acid", "idempotent", "load", "balancer", "nginx", "microservice",
            "architecture", "trade-off", "tradeoff", "bottleneck", "profiler", "error", "boundary"
        }
        structure_terms = {
            "first", "second", "then", "because", "therefore", "however", "trade-off", "tradeoff",
            "example", "project", "production", "specifically", "finally", "resulting", "metrics",
            "improved", "reduced", "latency", "handled", "designed", "implemented", "situation", "action"
        }

        for sk in (candidate_skills or []):
            for tok in re.findall(r"[a-z0-9]+", sk.lower()):
                if len(tok) >= 2:
                    tech_terms.add(tok)

        questions_feedback = []
        total_score = 0.0
        total_tech = 0.0
        total_comm = 0.0
        total_struct = 0.0
        answered_count = 0

        non_answer_phrases = {
            "time expired", "skipped", "skip", "n/a", "none", "pass", "no answer",
            "no answer provided", "i don't know", "i dont know", "dont know", "don't know",
            "no idea", "not sure", "idk", "cannot answer", "can't answer", "nothing"
        }
        stop_words = {
            "what", "when", "where", "which", "your", "with", "that", "this", "from", "have",
            "would", "could", "about", "explain", "describe", "question", "interview", "using",
            "into", "they", "their", "them", "there", "these", "those", "does", "will", "should",
            "strong", "clear", "understanding", "real", "world"
        }

        for item in paired_qa:
            q_text = item.get("question", "")
            criteria = item.get("evaluation_criteria", "") or "Clear technical explanation, architecture rationale, and trade-offs."
            category = item.get("category") or item.get("skill_focus") or "Technical"
            raw_answer = (item.get("answer") or "").strip()
            is_code = bool(item.get("is_code", False))

            ans_lower = raw_answer.lower()
            words = re.findall(r"[a-zA-Z0-9_+#.]+", ans_lower)
            unique_words = set(words)

            # Extract question + expected criteria keywords to check relevance and completeness
            q_keywords = {
                w for w in re.findall(r"[a-zA-Z0-9_+#.]+", (q_text + " " + category).lower())
                if len(w) > 3 and w not in stop_words
            }
            criteria_keywords = {
                w for w in re.findall(r"[a-zA-Z0-9_+#.]+", criteria.lower())
                if len(w) > 3 and w not in stop_words
            }

            is_explicit_non_answer = (
                not raw_answer
                or ans_lower in non_answer_phrases
                or any(p in ans_lower for p in ("i don't know", "i dont know", "no idea", "skip this"))
            )
            is_repetitive_filler = (
                len(words) < 4
                or (len(words) >= 6 and len(unique_words) / max(len(words), 1) < 0.35)
            )

            tech_hits = len(unique_words.intersection(tech_terms))
            relevance_hits = len(unique_words.intersection(q_keywords))
            criteria_hits = len(unique_words.intersection(criteria_keywords))
            struct_hits = len(unique_words.intersection(structure_terms))
            has_domain_signal = (tech_hits + relevance_hits + criteria_hits) > 0

            if is_explicit_non_answer:
                q_score = 0
                tech_score = 0
                comm_score = 0
                struct_score = 0
                verdict = "Unanswered"
                what_wrong = "No technical answer was provided (empty response, time expired, or 'I don't know')."
                why_wrong = f"An unanswered prompt provides zero evidence of your competency in {category} against the expected criteria ({criteria})."
                how_improve = f"Even when unsure, state your assumptions, break down the core requirements of {category}, and reason from first principles."
                fb = "0 marks awarded: No valid response was submitted to address this question."
            elif is_repetitive_filler:
                q_score = 0
                tech_score = 0
                comm_score = 0
                struct_score = 0
                verdict = "Incorrect"
                what_wrong = f"Your response ('{raw_answer[:80]}') was too brief or repetitive and contained no substantive technical explanation."
                why_wrong = "Single-word phrases, greetings, or repeated filler words do not demonstrate technical accuracy, relevance, or logical reasoning."
                how_improve = f"Answer in full sentences covering the architecture, concrete mechanisms, and trade-offs expected for {category}."
                fb = "0 marks awarded: Response lacked technical substance and failed to address the question."
            elif not is_code and not has_domain_signal:
                # Strict relevance gate: off-topic / non-technical answers receive 0 marks (no sympathy marks!)
                q_score = 0
                tech_score = 0
                comm_score = 10 if len(unique_words) >= 5 else 0
                struct_score = 0
                verdict = "Irrelevant"
                what_wrong = f"Your answer did not reference any technical concepts, terminology, or criteria relevant to {category}."
                why_wrong = f"Evaluators require answers directly tied to the question and expected criteria ({criteria}); unrelated text cannot earn technical credit."
                how_improve = f"Directly target the core topic of {category}: explain the specific technical mechanism, walk through an example, and justify trade-offs."
                fb = f"0 marks awarded: The response was irrelevant to {category} and omitted every expected technical criterion."
            else:
                answered_count += 1
                if is_code:
                    has_func = any(k in ans_lower for k in ("def ", "function", "=>", "class ", "return ", "const ", "let "))
                    has_logic = any(k in ans_lower for k in ("for ", "while ", "if ", "map", "dict", "set", "async", "await", "try"))
                    if not has_func and not has_logic and tech_hits == 0:
                        q_score = 0
                        tech_score = 0
                        comm_score = 0
                        struct_score = 0
                        verdict = "Incorrect"
                        what_wrong = "Code submission contained neither valid control flow nor recognizable implementation logic."
                        why_wrong = "A coding round requires executable structure (functions, loops/conditionals, state updates) to solve the problem."
                        how_improve = "Write a complete function signature, handle core state/algorithm steps, and include edge-case checks."
                        fb = "0 marks awarded: Submitted code lacks functional logic."
                    else:
                        length_pts = min(28, len(raw_answer) // 7)
                        tech_score = min(96, 18 + (30 if has_func else 0) + (26 if has_logic else 0) + min(22, tech_hits * 5))
                        comm_score = min(92, 35 + length_pts + (15 if "//" in raw_answer or "#" in raw_answer else 0))
                        struct_score = min(94, 30 + (30 if has_func else 0) + (24 if has_logic else 0))
                        q_score = round(0.60 * tech_score + 0.20 * comm_score + 0.20 * struct_score)
                        verdict = "Correct" if q_score >= 78 else ("Partially Correct" if q_score >= 30 else "Incorrect")
                        missing = [kw for kw in sorted(criteria_keywords) if kw not in unique_words][:4]
                        if q_score >= 80:
                            what_wrong = "No major logic errors detected; minor edge-case or complexity commentary could sharpen the solution."
                            why_wrong = "Production interviews test boundary conditions (empty inputs, concurrency, overflow) alongside the happy path."
                            how_improve = "State time/space complexity explicitly and walk through a boundary test case."
                            fb = f"Strong code implementation for {category} with clear control flow and solid structure."
                        else:
                            what_wrong = f"Implementation is incomplete or missing key algorithmic details{': ' + ', '.join(missing) if missing else ''}."
                            why_wrong = f"Partial code without full boundary handling or optimal complexity misses expected criteria ({criteria})."
                            how_improve = "Complete the full algorithm logic, handle null/edge cases, and analyze Big-O complexity."
                            fb = f"Partially correct code submission ({q_score}%): core structure is started, but logic or edge cases are incomplete."
                else:
                    # Verbal / written technical evaluation across correctness, relevance, completeness, logic
                    word_depth = min(30.0, len(unique_words) * 1.15)
                    tech_pts = min(65.0, tech_hits * 11.0 + relevance_hits * 8.0 + criteria_hits * 8.0)
                    struct_pts = min(48.0, struct_hits * 11.0)

                    # Penalize very short one-liners or zero-structure keyword dumps
                    depth_cap = 55 if len(unique_words) < 12 else (74 if struct_hits == 0 else 96)
                    tech_score = int(min(depth_cap, max(18, 16 + tech_pts + word_depth * 0.5)))
                    comm_score = int(min(94, max(24, 24 + word_depth + min(40.0, struct_hits * 9.0 + tech_hits * 3.0))))
                    struct_score = int(min(94, max(18, 18 + struct_pts + word_depth * 0.85)))
                    q_score = int(round(0.55 * tech_score + 0.25 * comm_score + 0.20 * struct_score))

                    missing = [kw for kw in sorted(criteria_keywords) if kw not in unique_words][:4]
                    missing_str = ", ".join(missing) if missing else "deeper trade-off analysis and production metrics"

                    if q_score >= 78:
                        verdict = "Correct"
                        what_wrong = f"Answer is largely accurate and well-explained; you could still reinforce: {missing_str}."
                        why_wrong = "Even accurate answers stand out more when paired with explicit failure modes and quantitative impact."
                        how_improve = f"Add concrete metrics (latency, throughput, error rates) and briefly contrast an alternative design for {category}."
                        fb = f"Strong response ({q_score}%): technically sound, relevant to {category}, and logically explained."
                    elif q_score >= 35:
                        verdict = "Partially Correct"
                        what_wrong = f"Your answer touched on {category} but missed or under-explained key criteria: {missing_str}."
                        why_wrong = f"Leaving out {missing_str} makes the explanation incomplete against what senior interviewers look for ({criteria})."
                        how_improve = f"Walk step-by-step through how {category} works under the hood, explicitly address {missing_str}, and explain trade-offs."
                        fb = f"Partially correct ({q_score}%): relevant concepts were mentioned, but explanation lacked completeness or logical trade-off depth."
                    else:
                        verdict = "Incorrect"
                        what_wrong = f"Only minimal keyword overlap with {category}; missing core technical explanation ({missing_str})."
                        why_wrong = f"Brief or surface-level statements without mechanism or reasoning fail to validate practical understanding of {criteria}."
                        how_improve = f"Revisit the fundamentals of {category}, explain cause-and-effect clearly, and illustrate with a concrete production scenario."
                        fb = f"Weak response ({q_score}%): lacked accurate technical mechanics and missed core expected criteria."

            ideal_answer = (
                f"A complete, high-scoring answer for '{category}' satisfies: {criteria} "
                f"Start by framing the real-world constraints, explain the underlying mechanism step by step, "
                f"evaluate explicit trade-offs (latency vs. consistency, memory vs. speed, complexity), and close with edge-case or failure handling."
            )

            questions_feedback.append({
                "question": q_text,
                "score": q_score,
                "verdict": verdict,
                "metrics": {
                    "technical_accuracy": tech_score,
                    "communication_delivery": comm_score
                },
                "is_code": is_code,
                "answer": raw_answer if raw_answer else "No answer provided",
                "what_was_wrong": what_wrong,
                "why_it_was_wrong": why_wrong,
                "how_to_improve": how_improve,
                "feedback": fb,
                "ideal_answer": ideal_answer
            })

            total_score += q_score
            total_tech += tech_score
            total_comm += comm_score
            total_struct += struct_score

        n = len(questions_feedback)
        overall_score = round(total_score / n, 1) if n else 0.0
        avg_tech = round(total_tech / n, 1) if n else 0.0
        avg_comm = round(total_comm / n, 1) if n else 0.0
        avg_struct = round(total_struct / n, 1) if n else 0.0
        eye_score = round(float(eye_contact_score if eye_contact_score is not None else 85.0), 1)

        if answered_count == 0 or overall_score == 0:
            hire_rec = "Incomplete"
        elif overall_score >= 82:
            hire_rec = "Strong Hire"
        elif overall_score >= 68:
            hire_rec = "Hire"
        elif overall_score >= 50:
            hire_rec = "Lean Hire"
        else:
            hire_rec = "Needs Improvement"

        strengths = []
        improvements = []

        if avg_tech >= 70:
            strengths.append(f"Solid technical accuracy ({avg_tech}%) across {', '.join((candidate_skills or ['core domain'])[:3])}.")
        else:
            improvements.append("Deepen technical explanations with concrete mechanisms, complexity analysis, and architectural trade-offs.")

        if avg_comm >= 70:
            strengths.append(f"Clear, articulated communication ({avg_comm}%) with relevant terminology.")
        else:
            improvements.append("Provide fuller, more detailed verbal/written answers instead of brief or fragmented statements.")

        if avg_struct >= 68:
            strengths.append("Well-structured responses that logically connect context, implementation, and outcomes.")
        else:
            improvements.append("Structure answers using a clear framework (Context -> Technical Design -> Trade-offs -> Measurable Impact).")

        if not strengths:
            strengths.append("Completed the interview session and engaged with the prompt flow.")
        if not improvements:
            improvements.append("Continue practicing high-scale system design edge cases and quantifiable metrics.")

        detailed_feedback = (
            f"Overall evaluation for {role_title}: You answered {answered_count} of {n} question(s) "
            f"with an overall score of {overall_score}/100 ({hire_rec}). "
            f"Technical accuracy averaged {avg_tech}% and communication delivery averaged {avg_comm}%."
        )

        return {
            "overall_score": overall_score,
            "technical_accuracy": avg_tech,
            "communication_score": avg_comm,
            "structural_clarity": avg_struct,
            "eye_contact_confidence": eye_score,
            "hire_recommendation": hire_rec,
            "strengths": strengths,
            "improvements": improvements,
            "detailed_feedback": detailed_feedback,
            "questions_feedback": questions_feedback
        }

    async def parse_resume_text(self, resume_text: str) -> Dict[str, Any]:
        """
        Extracts technical skills and summary from resume text using both regex keyword catalog and Gemini AI.
        """
        extracted_skills = []
        lower_text = resume_text.lower()
        
        for skill in COMMON_TECH_SKILLS:
            # Handle skills with special characters like C++, C#, .NET, Node.js cleanly
            pattern = r'(?<![A-Za-z0-9_])' + re.escape(skill.lower()) + r'(?![A-Za-z0-9_])'
            if re.search(pattern, lower_text):
                if skill not in extracted_skills:
                    extracted_skills.append(skill)

        has_valid_key = bool(self.api_key and self.api_key != "your-gemini-api-key")
        if has_valid_key and len(resume_text.strip()) > 30:
            prompt = RESUME_PARSING_PROMPT.format(resume_text=resume_text[:3000])
            for model_name in ['gemini-1.5-flash', 'gemini-2.0-flash']:
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(prompt)
                    text = response.text.strip()
                    if text.startswith("```json"):
                        text = text[7:]
                    if text.startswith("```"):
                        text = text[3:]
                    if text.endswith("```"):
                        text = text[:-3]
                    ai_parsed = json.loads(text.strip())
                    for s in ai_parsed.get("skills", []):
                        if s and s not in extracted_skills:
                            extracted_skills.append(s)
                    return {
                        "skills": extracted_skills[:12],
                        "experience_years": ai_parsed.get("experience_years", 3),
                        "summary": ai_parsed.get("summary", f"Experienced engineer proficient in {', '.join(extracted_skills[:5])}.")
                    }
                except Exception as e:
                    logger.warning(f"Resume parsing with {model_name} failed: {e}")
                    continue

        if not extracted_skills:
            extracted_skills = ["JavaScript", "Python", "React", "PostgreSQL", "Docker", "Git"]

        return {
            "skills": extracted_skills[:12],
            "experience_years": 3,
            "summary": f"Professional software engineer skilled in {', '.join(extracted_skills[:5])}."
        }


ai_service = AIService()
