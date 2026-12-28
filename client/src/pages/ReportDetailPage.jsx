import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { 
  Award, 
  CheckCircle2, 
  AlertCircle, 
  ArrowLeft, 
  RotateCcw, 
  Download, 
  Sparkles, 
  ChevronDown, 
  ChevronUp, 
  Target, 
  TrendingUp, 
  Eye, 
  MessageSquare,
  Trash2
} from "lucide-react";
import { interviewService } from "../services/interviewService";

function ReportDetailPage() {
  const navigate = useNavigate();
  const { id } = useParams();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [expandedQIndex, setExpandedQIndex] = useState(0);

  useEffect(() => {
    async function loadReport() {
      try {
        const data = await interviewService.getReport(id || "int_demo");
        setReport(data);
      } catch (err) {
        console.error("Error loading report:", err);
        setError("Failed to load interview report. It may not exist or the interview was aborted.");
      } finally {
        setLoading(false);
      }
    }
    loadReport();
  }, [id]);

  const handleDelete = async () => {
    if (window.confirm("Are you sure you want to delete this report? This action cannot be undone.")) {
      try {
        await interviewService.deleteReport(id);
        navigate("/report");
      } catch (err) {
        console.error("Failed to delete report:", err);
      }
    }
  };

  if (loading) {
    return (
      <div className="min-h-[60vh] flex items-center justify-center">
        <div className="text-center space-y-3">
          <div className="w-10 h-10 border-3 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-sm font-semibold text-slate-300">Loading your interview report...</p>
        </div>
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="min-h-[60vh] flex items-center justify-center">
        <div className="text-center space-y-4 bg-slate-900/80 p-8 rounded-3xl border border-rose-500/20 max-w-md">
          <AlertCircle className="w-12 h-12 text-rose-500 mx-auto" />
          <h2 className="text-xl font-bold text-white">Report Not Found</h2>
          <p className="text-sm text-slate-400">{error || "The interview report is unavailable or incomplete."}</p>
          <button
            onClick={() => navigate("/report")}
            className="mt-4 px-6 py-2 rounded-xl bg-slate-800 text-slate-200 hover:bg-slate-700 font-semibold transition-all"
          >
            Back to Reports
          </button>
        </div>
      </div>
    );
  }

  const scores = report.scores || {
    technical_accuracy: report.technical_accuracy || 0,
    structural_clarity: report.structural_clarity || 0,
    communication_delivery: report.communication_score || 0,
    eye_contact_confidence: report.eye_contact_confidence || 0
  };

  const scoreMetrics = [
    { label: "Technical Accuracy", score: scores.technical_accuracy, icon: Target, color: "text-emerald-400" },
    { label: "Structural Clarity", score: scores.structural_clarity, icon: TrendingUp, color: "text-indigo-400" },
    { label: "Communication & Delivery", score: scores.communication_delivery, icon: MessageSquare, color: "text-purple-400" },
    { label: "Eye Contact & Pose", score: scores.eye_contact_confidence, icon: Eye, color: "text-amber-400" },
  ];

  return (
    <div className="max-w-5xl mx-auto space-y-8 animate-in fade-in duration-300">
      
      {/* Top Header Controls */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <button
          onClick={() => navigate("/report")}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-300 text-xs font-semibold hover:bg-slate-800 transition-all"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Reports</span>
        </button>

        <div className="flex items-center gap-3">
          <button
            onClick={handleDelete}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-rose-400 hover:bg-rose-500/10 hover:border-rose-500/20 text-xs font-semibold transition-all"
          >
            <Trash2 className="w-4 h-4" />
            <span>Delete</span>
          </button>
          <button
            onClick={() => window.print()}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-300 text-xs font-semibold hover:bg-slate-800 transition-all"
          >
            <Download className="w-4 h-4" />
            <span>Export Summary</span>
          </button>
          <Link
            to="/create-interview"
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white text-xs font-bold shadow-lg shadow-indigo-600/25 transition-all"
          >
            <RotateCcw className="w-4 h-4" />
            <span>Retake Interview</span>
          </Link>
        </div>
      </div>

      {/* Main Score Hero Card */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-3xl p-8 backdrop-blur-xl shadow-2xl relative overflow-hidden">
        <div className="absolute -top-24 -right-24 w-80 h-80 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />

        <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-center">
          
          {/* Overall Dial Ring */}
          <div className="md:col-span-5 flex flex-col items-center justify-center text-center space-y-4">
            <div className="relative w-40 h-40 flex items-center justify-center">
              <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="42" stroke="currentColor" strokeWidth="8" className="text-slate-800" fill="transparent" />
                {report.status !== 'Aborted' && (
                  <circle
                    cx="50"
                    cy="50"
                    r="42"
                    stroke="url(#gradient)"
                    strokeWidth="8"
                    strokeDasharray="264"
                    strokeDashoffset={264 - (264 * report.overall_score) / 100}
                    strokeLinecap="round"
                    fill="transparent"
                    className="transition-all duration-1000"
                  />
                )}
                <defs>
                  <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#6366f1" />
                    <stop offset="100%" stopColor="#10b981" />
                  </linearGradient>
                </defs>
              </svg>

              <div className="absolute flex flex-col items-center">
                <span className="text-4xl font-black text-white">{report.status === 'Aborted' ? 'N/A' : Math.round(report.overall_score || 0)}</span>
                <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-widest">{report.status === 'Aborted' ? 'ABORTED' : 'OUT OF 100'}</span>
              </div>
            </div>

            <div className="space-y-1">
              <div className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold ${report.status === 'Aborted' ? 'bg-rose-500/10 border border-rose-500/20 text-rose-400' : 'bg-emerald-500/10 border border-emerald-500/20 text-emerald-400'}`}>
                {report.status === 'Aborted' ? <AlertCircle className="w-3.5 h-3.5" /> : <Award className="w-3.5 h-3.5" />}
                <span>{report.hire_recommendation}</span>
              </div>
              <p className="text-xs text-slate-400">Evaluated for {report.role}</p>
              {report.detailed_feedback && (
                <p className="text-xs text-slate-300 leading-relaxed pt-2 max-w-md">
                  {report.detailed_feedback}
                </p>
              )}
            </div>
          </div>

          {/* Sub Metric Grid */}
          <div className="md:col-span-7 grid grid-cols-2 gap-4">
            {scoreMetrics.map((m, idx) => {
              const displayScore = Math.max(0, m.score);
              const isZeroEyeContact = displayScore === 0 && m.label.includes("Eye Contact");
              return (
                <div key={idx} className={`bg-slate-950/60 border ${isZeroEyeContact ? 'border-rose-500/30' : 'border-slate-800'} rounded-2xl p-4 space-y-2 relative overflow-hidden`}>
                  {isZeroEyeContact && <div className="absolute top-0 right-0 w-16 h-16 bg-rose-500/10 blur-xl pointer-events-none" />}
                  <div className="flex items-center justify-between relative z-10">
                    <span className="text-xs font-semibold text-slate-400">{m.label}</span>
                    <m.icon className={`w-4 h-4 ${isZeroEyeContact ? 'text-rose-400' : m.color}`} />
                  </div>
                  <div className="flex items-end gap-2 relative z-10">
                    <div className={`text-2xl font-extrabold ${isZeroEyeContact ? 'text-rose-400' : 'text-white'}`}>{displayScore}%</div>
                    {isZeroEyeContact && (
                      <span className="text-[10px] font-bold text-rose-400 uppercase tracking-wider mb-1">
                        (No Face Detected)
                      </span>
                    )}
                  </div>
                  <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden relative z-10">
                    <div className={`h-full rounded-full ${isZeroEyeContact ? 'bg-rose-400' : m.color.replace('text-', 'bg-')}`} style={{ width: `${displayScore}%` }} />
                  </div>
                </div>
              );
            })}
          </div>

        </div>
      </div>

      {/* Strengths & Improvements Columns */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        
        {/* Strengths */}
        <div className="bg-slate-900/80 border border-slate-800 rounded-3xl p-6 backdrop-blur-xl shadow-xl space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            <span>Key Technical Strengths</span>
          </h2>
          <ul className="space-y-2.5">
            {(report.strengths || []).map((str, i) => (
              <li key={i} className="flex items-start gap-2.5 text-xs text-slate-300 leading-relaxed bg-slate-950/40 p-3 rounded-xl border border-slate-800/60">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-1.5 shrink-0" />
                <span>{str}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Improvements */}
        <div className="bg-slate-900/80 border border-slate-800 rounded-3xl p-6 backdrop-blur-xl shadow-xl space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <AlertCircle className="w-5 h-5 text-indigo-400" />
            <span>Actionable Growth Areas</span>
          </h2>
          <ul className="space-y-2.5">
            {(report.improvements || []).map((imp, i) => (
              <li key={i} className="flex items-start gap-2.5 text-xs text-slate-300 leading-relaxed bg-slate-950/40 p-3 rounded-xl border border-slate-800/60">
                <div className="w-1.5 h-1.5 rounded-full bg-indigo-400 mt-1.5 shrink-0" />
                <span>{imp}</span>
              </li>
            ))}
          </ul>
        </div>

      </div>

      {/* Question-by-Question Deep Dive */}
      <div className="space-y-4">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-purple-400" />
          <span>Question & Response Breakdown</span>
        </h2>

        <div className="space-y-3">
          {(report.questions_feedback || []).map((item, idx) => {
            const isOpen = expandedQIndex === idx;
            const verdict =
              item.verdict ||
              (item.score === 0
                ? "Incorrect / Unanswered"
                : item.score >= 78
                ? "Correct"
                : item.score >= 35
                ? "Partially Correct"
                : "Incorrect");
            const verdictBadgeClass =
              item.score >= 78
                ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
                : item.score >= 35
                ? "bg-amber-500/15 text-amber-300 border-amber-500/30"
                : "bg-rose-500/15 text-rose-300 border-rose-500/30";
            const scoreColorClass =
              item.score >= 78 ? "text-emerald-400" : item.score >= 35 ? "text-amber-400" : "text-rose-400";

            return (
              <div key={idx} className="bg-slate-900/80 border border-slate-800 rounded-2xl overflow-hidden backdrop-blur-xl shadow-lg transition-all">
                <button
                  onClick={() => setExpandedQIndex(isOpen ? null : idx)}
                  className="w-full p-5 flex items-center justify-between text-left hover:bg-slate-800/40 transition-colors gap-4"
                >
                  <div className="flex items-center gap-4 min-w-0">
                    <span className="w-8 h-8 rounded-xl bg-indigo-500/10 text-indigo-400 font-extrabold text-xs flex items-center justify-center border border-indigo-500/20 shrink-0">
                      Q{idx + 1}
                    </span>
                    <div className="min-w-0">
                      <h3 className="font-bold text-white text-sm line-clamp-1">{item.question}</h3>
                      <div className="flex flex-wrap items-center gap-2 mt-1">
                        <p className="text-xs text-slate-400">
                          Score: <strong className={scoreColorClass}>{item.score}%</strong>
                        </p>
                        <span className={`px-2 py-0.5 rounded-md text-[10px] font-bold border ${verdictBadgeClass}`}>
                          {verdict}
                        </span>
                      </div>
                    </div>
                  </div>
                  {isOpen ? <ChevronUp className="w-5 h-5 text-slate-400 shrink-0" /> : <ChevronDown className="w-5 h-5 text-slate-400 shrink-0" />}
                </button>

                {isOpen && (
                  <div className="p-5 pt-0 border-t border-slate-800/60 space-y-5 bg-slate-950/40 animate-in fade-in duration-150">
                    
                    {/* Per-Question Metrics */}
                    {item.metrics && (
                      <div className="grid grid-cols-2 gap-4 pb-4 border-b border-slate-800/60">
                        <div className="space-y-1.5">
                          <div className="flex items-center justify-between">
                            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider flex items-center gap-1.5"><Target className="w-3.5 h-3.5 text-emerald-400" /> Technical Accuracy</span>
                            <span className="text-xs font-extrabold text-white">{item.metrics.technical_accuracy}%</span>
                          </div>
                          <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                            <div className="h-full rounded-full bg-emerald-400" style={{ width: `${item.metrics.technical_accuracy}%` }} />
                          </div>
                        </div>
                        <div className="space-y-1.5">
                          <div className="flex items-center justify-between">
                            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider flex items-center gap-1.5"><MessageSquare className="w-3.5 h-3.5 text-purple-400" /> Communication</span>
                            <span className="text-xs font-extrabold text-white">{item.metrics.communication_delivery}%</span>
                          </div>
                          <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                            <div className="h-full rounded-full bg-purple-400" style={{ width: `${item.metrics.communication_delivery}%` }} />
                          </div>
                        </div>
                      </div>
                    )}

                    <div>
                      <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-2">
                        {item.is_code ? "Your Code Submission" : "Your Response Transcript"}
                      </span>
                      {item.is_code ? (
                        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-xs text-indigo-300 overflow-x-auto shadow-inner font-mono">
                          <pre><code>{item.answer}</code></pre>
                        </div>
                      ) : (
                        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-300 leading-relaxed italic relative">
                          <div className="absolute left-0 top-0 bottom-0 w-1 bg-slate-700 rounded-l-xl"></div>
                          "{item.answer}"
                        </div>
                      )}
                    </div>

                    {(item.what_was_wrong || item.why_it_was_wrong || item.how_to_improve) && (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {(item.what_was_wrong || item.why_it_was_wrong) && (
                          <div className="p-4 rounded-xl bg-rose-950/25 border border-rose-500/25 space-y-2">
                            {item.what_was_wrong && (
                              <div>
                                <span className="text-[11px] font-bold text-rose-400 uppercase tracking-wider block mb-1">
                                  What Was Wrong / Missing
                                </span>
                                <p className="text-xs text-rose-100/90 leading-relaxed">{item.what_was_wrong}</p>
                              </div>
                            )}
                            {item.why_it_was_wrong && (
                              <div className="pt-1 border-t border-rose-500/15">
                                <span className="text-[11px] font-bold text-rose-300 uppercase tracking-wider block mb-1">
                                  Why It Matters
                                </span>
                                <p className="text-xs text-slate-300 leading-relaxed">{item.why_it_was_wrong}</p>
                              </div>
                            )}
                          </div>
                        )}

                        {item.how_to_improve && (
                          <div className="p-4 rounded-xl bg-emerald-950/20 border border-emerald-500/25 space-y-1">
                            <span className="text-[11px] font-bold text-emerald-400 uppercase tracking-wider block mb-1">
                              How to Improve
                            </span>
                            <p className="text-xs text-emerald-100/90 leading-relaxed">{item.how_to_improve}</p>
                          </div>
                        )}
                      </div>
                    )}

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                      <div>
                        <span className="text-[11px] font-bold text-indigo-400 uppercase tracking-wider block mb-2">AI Evaluator Feedback</span>
                        <div className="p-4 rounded-xl bg-indigo-950/30 border border-indigo-500/20 text-xs text-indigo-200 leading-relaxed shadow-sm">
                          {item.feedback}
                        </div>
                      </div>

                      <div className="relative">
                        <span className="text-[11px] font-bold text-amber-400 uppercase tracking-wider flex items-center gap-1.5 mb-2">
                          <Sparkles className="w-3.5 h-3.5" /> Accurate Ideal Answer
                        </span>
                        <div className="p-4.5 rounded-xl bg-gradient-to-br from-amber-950/40 to-amber-900/10 border border-amber-500/30 text-xs text-amber-200 leading-relaxed shadow-md shadow-amber-500/5 relative overflow-hidden">
                          <div className="absolute top-0 right-0 w-16 h-16 bg-amber-500/10 rounded-full blur-xl pointer-events-none" />
                          <p className="relative z-10 font-medium">{item.ideal_answer}</p>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

    </div>
  );
}

export default ReportDetailPage;
