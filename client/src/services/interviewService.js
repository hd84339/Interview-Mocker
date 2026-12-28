import { apiClient } from "./apiClient";

const defaultMockInterviews = [
  {
    id: "int_101",
    role: "Senior Full Stack Engineer",
    type: "Technical & Architecture",
    level: "Senior",
    date: "2026-07-28",
    time: "14:30",
    score: 88,
    status: "Completed",
    questions_count: 5,
  },
  {
    id: "int_102",
    role: "Frontend Engineer",
    type: "React & UI Architecture",
    level: "Mid",
    date: "2026-07-25",
    time: "10:15",
    score: 92,
    status: "Completed",
    questions_count: 4,
  },
  {
    id: "int_104",
    role: "DevOps Engineer",
    type: "Infrastructure & CI/CD",
    level: "Senior",
    date: "2026-07-22",
    time: "09:00",
    score: 0,
    status: "Aborted",
    questions_count: 2,
  },
  {
    id: "int_103",
    role: "Backend Python Developer",
    type: "FastAPI & Microservices",
    level: "Senior",
    date: "2026-07-20",
    time: "16:45",
    score: 79,
    status: "Completed",
    questions_count: 5,
  },
];

const loadMockInterviews = () => {
  try {
    const stored = localStorage.getItem("mock_interviews_list");
    if (stored) return JSON.parse(stored);
  } catch (e) {
    console.error("Error reading localStorage", e);
  }
  localStorage.setItem("mock_interviews_list", JSON.stringify(defaultMockInterviews));
  return defaultMockInterviews;
};

export let mockInterviewsList = loadMockInterviews();

const REPORTS_STORAGE_KEY = "mockhora_reports_map";

function loadLocalReportsMap() {
  try {
    const raw = localStorage.getItem(REPORTS_STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

function saveLocalReport(interviewId, report) {
  try {
    const map = loadLocalReportsMap();
    map[String(interviewId)] = report;
    localStorage.setItem(REPORTS_STORAGE_KEY, JSON.stringify(map));
  } catch { }
}

function buildSkillQuestion(skills, qIndex, askedSet, role = "Software Engineer") {
  const rawSkills = skills && skills.length > 0 ? skills : ["JavaScript", "React", "Node.js", "PostgreSQL", "Docker"];
  const distinct = [];
  const seenCanon = new Set();
  for (const sk of rawSkills) {
    const canon = sk.toLowerCase().replace(".js", "").replace("restful ", "rest ").trim();
    if (!seenCanon.has(canon)) {
      seenCanon.add(canon);
      distinct.push(sk);
    }
  }
  const safeSkills = distinct.length > 0 ? distinct : ["JavaScript", "React", "Node.js", "PostgreSQL", "Docker"];
  const nonCoding = new Set(["css", "html", "tailwind css", "git"]);
  const codingSkills = safeSkills.filter((s) => !nonCoding.has(s.toLowerCase()));
  const codePool = codingSkills.length > 0 ? codingSkills : safeSkills;

  const s1 = safeSkills[0];
  const s2 = safeSkills[1 % safeSkills.length];
  const s3 = codePool[2 % codePool.length];
  const s4 = codePool[3 % codePool.length];
  const activeSkill = safeSkills[qIndex % safeSkills.length];

  const pool = [
    {
      type: "technical",
      category: `${s1} Architecture`,
      text: `Welcome! Let's start with your experience as a ${role}. Can you walk me through a production project where you used ${s1}, covering your architecture decisions and technical trade-offs?`,
    },
    {
      type: "technical",
      category: `${s2} Performance & Debugging`,
      text: `Now focusing on ${s2}: how do you diagnose and resolve performance bottlenecks, memory leaks, or latency issues when running ${s2} at scale?`,
    },
    {
      type: "coding",
      category: `${s3} Practical Implementation`,
      text: `Let's do a coding exercise aligned with ${s3}. Implement an in-memory rate limiter or task queue that throttles concurrent requests and retries failures with exponential backoff.`,
    },
    {
      type: "system_design",
      category: `${s4} Scalability & Design`,
      text: `For system design: how would you architect a distributed, fault-tolerant service combining ${s2} and ${s4} to handle 50,000 requests per second with strong data consistency?`,
    },
    {
      type: "technical",
      category: `${activeSkill} Security & Resilience`,
      text: `When shipping production workloads with ${activeSkill}, what security risks, failure modes, and zero-downtime deployment safeguards do you prioritize?`,
    },
    {
      type: "behavioral",
      category: `${activeSkill} Collaboration & Trade-offs`,
      text: `Tell me about a time you faced a difficult technical trade-off involving ${activeSkill}. How did you evaluate options and align your team?`,
    },
  ];

  for (const item of pool) {
    if (!askedSet.has(item.text.trim().toLowerCase())) {
      return {
        id: qIndex + 1,
        type: item.type,
        category: item.category,
        text: item.text,
        question: item.text,
      };
    }
  }

  const fallbackText = `Question ${qIndex + 1} (${activeSkill}): How do you design automated tests, observability, and circuit-breaker error boundaries for ${activeSkill} services?`;
  return {
    id: qIndex + 1,
    type: qIndex % 3 === 2 ? "coding" : "technical",
    category: `${activeSkill} Mastery`,
    text: fallbackText,
    question: fallbackText,
  };
}

function evaluateLocalSessionReport(session, eyeContactScore = 86) {
  const questions = session?.questions || [];
  const responses = session?.responses || [];
  const skills = session?.skills || [];

  const techKeywords = new Set([
    "api", "rest", "graphql", "cache", "redis", "database", "sql", "index", "async",
    "promise", "thread", "worker", "queue", "docker", "kubernetes", "scale", "latency",
    "throughput", "memory", "complexity", "jwt", "auth", "security", "test", "react",
    "state", "hook", "node", "express", "fastapi", "python", "typescript", "javascript",
    "langchain", "rag", "vector", "chromadb", "retry", "backoff", "consistency",
    "transaction", "architecture", "tradeoff", "trade-off", "monitoring", "logging",
    ...skills.map((s) => s.toLowerCase()),
  ]);

  const paired = [];
  for (let i = 0; i < questions.length; i++) {
    const q = questions[i];
    const resp = responses.find((r) => String(r.question_id) === String(q.id)) || responses[i];
    if (!resp && i > 0) continue;
    paired.push({ q, resp });
  }

  const nonAnswerSet = new Set([
    "time expired", "skipped", "skip", "n/a", "none", "pass", "no answer",
    "no answer provided", "i don't know", "i dont know", "dont know", "don't know",
    "no idea", "not sure", "idk", "cannot answer", "can't answer", "nothing",
  ]);
  const stopWords = new Set([
    "what", "when", "where", "which", "your", "with", "that", "this", "from", "have",
    "would", "could", "about", "explain", "describe", "question", "interview", "using", "into",
  ]);

  const questions_feedback = paired.map(({ q, resp }) => {
    const qText = q.question || q.text || "";
    const criteria = q.evaluation_criteria || "Clear technical explanation, architecture rationale, and trade-offs.";
    const ans = (resp?.answer || "").trim();
    const ansLower = ans.toLowerCase();
    const words = ansLower.match(/[a-z0-9_+#.]+/g) || [];
    const uniqueWords = new Set(words);
    const category = q.category || q.skill_focus || "Technical";

    const qKeywords = new Set(
      ((qText + " " + category + " " + criteria).toLowerCase().match(/[a-z0-9_+#.]+/g) || []).filter(
        (w) => w.length > 3 && !stopWords.has(w)
      )
    );

    let techHits = 0;
    let relHits = 0;
    uniqueWords.forEach((w) => {
      if (techKeywords.has(w)) techHits++;
      if (qKeywords.has(w)) relHits++;
    });

    const isExplicitNonAnswer =
      !ans ||
      nonAnswerSet.has(ansLower) ||
      ansLower.includes("i don't know") ||
      ansLower.includes("i dont know") ||
      ansLower.includes("no idea");
    const isRepetitiveFiller =
      words.length < 4 || (words.length >= 6 && uniqueWords.size / words.length < 0.35);

    let score = 0;
    let tech = 0;
    let comm = 0;
    let verdict = "Unanswered";
    let what_was_wrong = "";
    let why_it_was_wrong = "";
    let how_to_improve = "";
    let feedback = "";

    if (isExplicitNonAnswer) {
      verdict = "Unanswered";
      what_was_wrong = "No technical answer was provided (empty response, time expired, or 'I don't know').";
      why_it_was_wrong = `An unanswered prompt gives zero evidence of your ability in ${category}.`;
      how_to_improve = `Reason aloud from first principles about ${category}, state assumptions, and explain what you would check.`;
      feedback = "0 marks awarded: No valid response was submitted.";
    } else if (isRepetitiveFiller) {
      verdict = "Incorrect";
      what_was_wrong = "Response was too brief or repetitive and contained no technical explanation.";
      why_it_was_wrong = "Greetings, fragments, or repeated words do not address the question or expected criteria.";
      how_to_improve = `Provide a structured explanation covering architecture, mechanisms, and trade-offs for ${category}.`;
      feedback = "0 marks awarded: Response lacked technical substance.";
    } else if (!resp?.is_code && techHits + relHits === 0) {
      verdict = "Irrelevant";
      comm = uniqueWords.size >= 5 ? 10 : 0;
      what_was_wrong = `Your answer did not reference any technical concepts or terms relevant to ${category}.`;
      why_it_was_wrong = "Strict evaluation awards 0 marks for off-topic or unrelated responses regardless of length.";
      how_to_improve = `Address ${category} directly: describe the underlying mechanism, give a real example, and discuss trade-offs.`;
      feedback = `0 marks awarded: Answer was irrelevant to ${category}.`;
    } else {
      const lenPts = Math.min(32, uniqueWords.size * 1.2);
      const depthCap = uniqueWords.size < 12 ? 55 : 96;
      tech = Math.round(Math.min(depthCap, Math.max(18, 16 + techHits * 11 + relHits * 8 + lenPts * 0.5)));
      comm = Math.round(Math.min(94, Math.max(26, 26 + lenPts + Math.min(36, techHits * 5 + relHits * 3))));
      score = Math.round(0.65 * tech + 0.35 * comm);

      if (score >= 78) {
        verdict = "Correct";
        what_was_wrong = "Core answer is accurate; adding concrete metrics or failure edge cases would make it even stronger.";
        why_it_was_wrong = "Senior interviews differentiate good answers from top-tier ones through measurable impact and edge-case depth.";
        how_to_improve = `Include latency/throughput numbers and an explicit trade-off comparison for ${category}.`;
        feedback = `Strong answer (${score}%)! Clear technical depth and solid command of ${category}.`;
      } else if (score >= 35) {
        verdict = "Partially Correct";
        what_was_wrong = `Your answer touched on ${category} but missed full depth on expected criteria (${criteria}).`;
        why_it_was_wrong = "Omitting core mechanisms, constraints, or trade-offs leaves key evaluation criteria unsatisfied.";
        how_to_improve = `Explain how ${category} works step by step, cover edge cases, and compare architectural trade-offs.`;
        feedback = `Partially correct (${score}%): relevant concepts mentioned, but explanation lacked completeness.`;
      } else {
        verdict = "Incorrect";
        what_was_wrong = `Minimal relevant technical detail for ${category}.`;
        why_it_was_wrong = "Surface-level keywords without logical explanation fail to demonstrate practical mastery.";
        how_to_improve = `Walk through a concrete production scenario using ${category} and explain the cause-and-effect clearly.`;
        feedback = `Weak response (${score}%): lacked accurate technical mechanics and reasoning.`;
      }
    }

    return {
      question: qText,
      score,
      verdict,
      metrics: { technical_accuracy: tech, communication_delivery: comm },
      is_code: Boolean(resp?.is_code),
      answer: ans || "No answer provided",
      what_was_wrong,
      why_it_was_wrong,
      how_to_improve,
      feedback,
      ideal_answer: `A complete answer for ${category} satisfies: ${criteria} Explain the core mechanism, evaluate trade-offs, and cite measurable production outcomes.`,
    };
  });

  const n = questions_feedback.length;
  const overall = n ? Math.round((questions_feedback.reduce((a, b) => a + b.score, 0) / n) * 10) / 10 : 0;
  const avgTech = n ? Math.round((questions_feedback.reduce((a, b) => a + b.metrics.technical_accuracy, 0) / n) * 10) / 10 : 0;
  const avgComm = n ? Math.round((questions_feedback.reduce((a, b) => a + b.metrics.communication_delivery, 0) / n) * 10) / 10 : 0;
  const struct = n ? Math.round((avgTech * 0.45 + avgComm * 0.55) * 10) / 10 : 0;

  let hire = "Incomplete";
  if (n > 0 && overall > 0) {
    hire = overall >= 82 ? "Strong Hire" : overall >= 68 ? "Hire" : overall >= 50 ? "Lean Hire" : "Needs Improvement";
  }

  return {
    id: session.id,
    interview_id: session.id,
    role: session.role || session.role_title || "Software Engineer",
    level: session.level || session.experience_level || "Mid",
    status: n > 0 ? "Completed" : "Aborted",
    hire_recommendation: hire,
    overall_score: overall,
    technical_accuracy: avgTech,
    communication_score: avgComm,
    scores: {
      technical_accuracy: avgTech,
      structural_clarity: struct,
      communication_delivery: avgComm,
      eye_contact_confidence: Math.round(eyeContactScore || 86),
    },
    strengths:
      avgTech >= 70
        ? [`Demonstrated solid technical clarity across ${skills.slice(0, 3).join(", ") || "core topics"}.`]
        : ["Completed the mock interview session."],
    improvements:
      overall >= 80
        ? ["Include quantitative latency/throughput metrics to strengthen senior-level framing."]
        : ["Elaborate on concrete technical mechanisms, edge cases, and architectural trade-offs."],
    detailed_feedback: `Evaluation for ${session.role || "Software Engineer"}: Answered ${n} question(s) with an overall score of ${overall}/100 (${hire}).`,
    questions_feedback,
  };
}

export const interviewService = {
  async getRecentInterviews() {
    try {
      return await apiClient.get("/interviews");
    } catch {
      return mockInterviewsList;
    }
  },

  async createInterview(data) {
    try {
      return await apiClient.post("/interviews", {
        ...data,
        resume_id: data.resume_id || data.resumeId,
        skills: data.skills || []
      });
    } catch (err) {
      console.warn("Backend API unavailable, creating local demo interview session:", err.message);

      const skills = data.skills && data.skills.length > 0
        ? data.skills
        : (data.role?.toLowerCase().includes("react") || data.role?.toLowerCase().includes("frontend")
          ? ["React", "TypeScript", "State Management", "Next.js", "Tailwind CSS"]
          : ["Full Stack Architecture", "REST APIs", "PostgreSQL", "Docker", "System Design"]);

      const s1 = skills[0] || "Software Engineering";
      const s2 = skills[1] || s1;
      const s3 = skills[2] || s1;
      const s4 = skills[3] || s2;

      return {
        id: "int_" + Math.random().toString(36).substr(2, 9),
        role: data.role || "Software Engineer",
        level: data.level || "Mid",
        type: data.type || "Technical",
        duration: data.duration || 30,
        skills: skills,
        questions: [
          {
            id: 1,
            type: "technical",
            category: `${s1} Architecture`,
            text: `Welcome! Let's start with your technical background. Can you describe a production system you engineered using ${s1}, the key architectural patterns you selected, and how you evaluated the trade-offs?`,
            question: `Welcome! Let's start with your technical background. Can you describe a production system you engineered using ${s1}, the key architectural patterns you selected, and how you evaluated the trade-offs?`,
          },
          {
            id: 2,
            type: "technical",
            category: `${s2} Optimization & Mechanics`,
            text: `Focusing on ${s2}, how do you diagnose and resolve performance degradation, memory leaks, or concurrency race conditions under heavy production traffic?`,
            question: `Focusing on ${s2}, how do you diagnose and resolve performance degradation, memory leaks, or concurrency race conditions under heavy production traffic?`,
          },
          {
            id: 3,
            type: "coding",
            category: `${s1} Live Implementation`,
            text: `Let's work through a practical implementation challenge in ${s1}. How would you implement an asynchronous job processor or rate limiter with retry logic and backoff?`,
            question: `Let's work through a practical implementation challenge in ${s1}. How would you implement an asynchronous job processor or rate limiter with retry logic and backoff?`,
          },
          {
            id: 4,
            type: "system_design",
            category: `${s3} Scalability & Design`,
            text: `For system design: How would you architect a distributed, fault-tolerant service using ${s2} and ${s3} to handle high throughput with strict data consistency?`,
            question: `For system design: How would you architect a distributed, fault-tolerant service using ${s2} and ${s3} to handle high throughput with strict data consistency?`,
          },
          {
            id: 5,
            type: "technical",
            category: `${s4} Resilience & Security`,
            text: `In a mission-critical deployment leveraging ${s1} and ${s4}, what are the top security vulnerabilities and failure modes you protect against, and how do you ensure zero-downtime releases?`,
            question: `In a mission-critical deployment leveraging ${s1} and ${s4}, what are the top security vulnerabilities and failure modes you protect against, and how do you ensure zero-downtime releases?`,
          },
        ],
        created_at: new Date().toISOString(),
      };
    }
  },

  async startInterview(interviewId) {
    try {
      const res = await apiClient.post(`/interviews/${interviewId}/start`);
      if (res && res.question) return res;
    } catch (e) {
      console.warn("Backend start interview unavailable, using session questions:", e.message);
    }

    // Fallback: Read session stored from createInterview
    let s = null;
    try {
      const stored = sessionStorage.getItem("active_interview_session");
      s = stored ? JSON.parse(stored) : null;
    } catch { }

    const skills = s?.skills || [];
    const role = s?.role || s?.role_title || "Software Engineer";
    const firstQ =
      s?.questions && s.questions.length > 0
        ? {
          id: 1,
          type: s.questions[0].type || "technical",
          category: s.questions[0].category || `${skills[0] || "Role"} Overview`,
          text: s.questions[0].text || s.questions[0].question,
          question: s.questions[0].text || s.questions[0].question,
        }
        : buildSkillQuestion(skills, 0, new Set(), role);

    if (s) {
      s.questions = [firstQ];
      s.responses = s.responses || [];
      try {
        sessionStorage.setItem("active_interview_session", JSON.stringify(s));
      } catch { }
    }

    return {
      started_at: new Date().toISOString(),
      question: firstQ,
    };
  },

  async submitAnswer(interviewId, questionId, answerText, isCode = false, language = null, forceFinish = false, skipEmpty = false) {
    let apiRes = null;
    let apiSuccess = false;
    try {
      apiRes = await apiClient.post(`/interviews/${interviewId}/answers`, {
        question_id: questionId,
        answer: answerText,
        is_code: isCode,
        language: language,
        force_finish: forceFinish,
        skip_empty: skipEmpty
      });
      if (apiRes && (apiRes.question || apiRes.finished)) {
        apiSuccess = true;
      }
    } catch (err) {
      console.warn("Backend submit answer unavailable or errored:", err.message);
    }

    if (apiSuccess) {
      return apiRes;
    }

    // Fallback: Record response and generate strictly unique skill-tailored next question
    let session = null;
    try {
      const stored = sessionStorage.getItem("active_interview_session");
      session = stored ? JSON.parse(stored) : { id: interviewId, questions: [], responses: [], skills: [] };
    } catch {
      session = { id: interviewId, questions: [], responses: [], skills: [] };
    }

    session.responses = session.responses || [];
    if (!skipEmpty) {
      session.responses.push({
        question_id: questionId,
        answer: answerText,
        is_code: isCode,
        language,
      });
    }

    if (forceFinish) {
      try {
        sessionStorage.setItem("active_interview_session", JSON.stringify(session));
      } catch { }
      return { finished: true, question: null };
    }

    const askedSet = new Set(
      (session.questions || []).map((q) => (q.text || q.question || "").trim().toLowerCase()).filter(Boolean)
    );
    const nextIndex = (session.questions || []).length;
    const nextQ = buildSkillQuestion(session.skills, nextIndex, askedSet, session.role || "Software Engineer");

    session.questions = [...(session.questions || []), nextQ];
    try {
      sessionStorage.setItem("active_interview_session", JSON.stringify(session));
    } catch { }

    return {
      finished: false,
      question: nextQ,
    };
  },

  async generateReport(interviewId, eyeContactScore = 86) {
    try {
      if (interviewId && !String(interviewId).startsWith("int_")) {
        const res = await apiClient.post(`/reports/generate/${interviewId}`, {
          eye_contact_score: eyeContactScore,
        });
        if (res) return res;
      }
    } catch (err) {
      console.warn("Backend generateReport unavailable, generating local report:", err.message);
    }

    // Fallback local report generation from active session
    let session = null;
    try {
      const stored = sessionStorage.getItem("active_interview_session");
      session = stored ? JSON.parse(stored) : null;
    } catch { }

    if (!session || String(session.id) !== String(interviewId)) {
      session = { id: interviewId, role: "Software Engineer", questions: [], responses: [], skills: [] };
    }

    const localReport = evaluateLocalSessionReport(session, eyeContactScore);
    saveLocalReport(interviewId, localReport);

    // Also store in mockInterviewsList for RecentInterviews & ReportListPage
    const now = new Date();
    const entry = {
      id: interviewId,
      role: localReport.role,
      type: session.type || "Technical",
      level: localReport.level,
      date: now.toISOString().slice(0, 10),
      time: now.toTimeString().slice(0, 5),
      score: Math.round(localReport.overall_score),
      status: localReport.status,
      questions_count: (localReport.questions_feedback || []).length,
    };
    mockInterviewsList = [entry, ...mockInterviewsList.filter((m) => String(m.id) !== String(interviewId))];
    try {
      localStorage.setItem("mock_interviews_list", JSON.stringify(mockInterviewsList));
    } catch { }

    return localReport;
  },

  async getReport(interviewId) {
    try {
      if (!interviewId || interviewId === "int_demo") {
        throw new Error("Demo interview, skipping API call");
      }
      if (!String(interviewId).startsWith("int_")) {
        return await apiClient.get(`/reports/${interviewId}`);
      }
    } catch (err) {
      console.warn("Backend getReport unavailable, checking local reports:", err.message);
    }

    const localMap = loadLocalReportsMap();
    if (localMap[String(interviewId)]) {
      return localMap[String(interviewId)];
    }

    // Check if it's one of the demo interviews in mockInterviewsList
    const demoItem = mockInterviewsList.find((m) => String(m.id) === String(interviewId));
    if (demoItem) {
      return {
        interview_id: demoItem.id,
        role: demoItem.role,
        level: demoItem.level,
        status: demoItem.status,
        hire_recommendation: demoItem.status === "Aborted" ? "Not Evaluated" : demoItem.score >= 85 ? "Strong Hire" : "Hire",
        overall_score: demoItem.score,
        scores: {
          technical_accuracy: demoItem.score,
          structural_clarity: Math.max(0, demoItem.score - 3),
          communication_delivery: Math.max(0, demoItem.score - 1),
          eye_contact_confidence: demoItem.status === "Aborted" ? 0 : 86,
        },
        strengths: demoItem.status === "Aborted" ? [] : ["Clear architectural trade-off reasoning and structured delivery."],
        improvements: demoItem.status === "Aborted" ? ["Complete the interview session to receive full scoring."] : ["Include more quantitative production metrics."],
        detailed_feedback: `Summary evaluation for ${demoItem.role}.`,
        questions_feedback: [],
      };
    }

    throw new Error("Report not found");
  },

  async deleteReport(interviewId) {
    try {
      if (interviewId && interviewId !== "int_demo" && !String(interviewId).startsWith("int_")) {
        await apiClient.delete(`/reports/${interviewId}`);
      }
    } catch (err) {
      console.warn("Backend deleteReport unavailable:", err.message);
    }

    mockInterviewsList = mockInterviewsList.filter((r) => String(r.id) !== String(interviewId));
    try {
      localStorage.setItem("mock_interviews_list", JSON.stringify(mockInterviewsList));
      const map = loadLocalReportsMap();
      delete map[String(interviewId)];
      localStorage.setItem(REPORTS_STORAGE_KEY, JSON.stringify(map));
    } catch { }
    return true;
  },
};
