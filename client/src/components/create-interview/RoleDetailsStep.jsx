import { useState } from "react";
import { Briefcase, ArrowRight, Plus, X, Sparkles } from "lucide-react";

const SUGGESTED_SKILLS = [
  "React",
  "TypeScript",
  "Node.js",
  "Python",
  "FastAPI",
  "PostgreSQL",
  "Docker",
  "AWS",
  "System Design",
  "Next.js",
];

export default function RoleDetailsStep({
  role,
  setRole,
  level,
  setLevel,
  type,
  setType,
  duration,
  setDuration,
  skills = [],
  setSkills,
  onNext,
}) {
  const [skillInput, setSkillInput] = useState("");

  const addSkill = (raw) => {
    const cleaned = (raw || "").trim();
    if (!cleaned || !setSkills) return;
    if (!skills.some((s) => s.toLowerCase() === cleaned.toLowerCase())) {
      setSkills([...skills, cleaned]);
    }
    setSkillInput("");
  };

  const removeSkill = (skillToRemove) => {
    if (!setSkills) return;
    setSkills(skills.filter((s) => s !== skillToRemove));
  };

  const handleSkillKeyDown = (e) => {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      addSkill(skillInput);
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      <h2 className="text-xl font-bold text-white flex items-center gap-2">
        <Briefcase className="w-5 h-5 text-indigo-400" />
        <span>Target Role & Scope</span>
      </h2>

      <div>
        <label className="block text-xs font-semibold text-slate-300 mb-2">
          Job Title / Target Role
        </label>
        <input
          type="text"
          value={role}
          onChange={(e) => setRole(e.target.value)}
          placeholder="e.g. Senior React Developer, DevOps Engineer"
          className="w-full bg-slate-950/70 border border-slate-800 rounded-xl px-4 py-3 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-2">
            Experience Level
          </label>
          <div className="grid grid-cols-4 gap-2">
            {["Junior", "Mid", "Senior", "Lead"].map((lvl) => (
              <button
                key={lvl}
                type="button"
                onClick={() => setLevel(lvl)}
                className={`py-2 rounded-xl text-xs font-bold border transition-all ${
                  level === lvl
                    ? "bg-indigo-600 text-white border-indigo-500 shadow-md shadow-indigo-600/20"
                    : "bg-slate-950/60 text-slate-400 border-slate-800 hover:text-slate-200"
                }`}
              >
                {lvl}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-2">
            Interview Type
          </label>
          <select
            value={type}
            onChange={(e) => setType(e.target.value)}
            className="w-full bg-slate-950/70 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-indigo-500"
          >
            <option>Technical & Architecture</option>
            <option>Behavioral & Leadership</option>
            <option>System Design & Scalability</option>
            <option>HR & Background Screening</option>
          </select>
        </div>
      </div>

      {/* Target Skills for Tailored Questions */}
      {setSkills && (
        <div className="space-y-2.5">
          <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
            <span>Target Skills (Questions will be tailored to these skills)</span>
          </label>

          <div className="flex gap-2">
            <input
              type="text"
              value={skillInput}
              onChange={(e) => setSkillInput(e.target.value)}
              onKeyDown={handleSkillKeyDown}
              placeholder="Add a skill (e.g. React, Python, SQL, AWS) and press Enter"
              className="flex-1 bg-slate-950/70 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
            />
            <button
              type="button"
              onClick={() => addSkill(skillInput)}
              className="px-4 py-2.5 rounded-xl bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 text-xs font-bold flex items-center gap-1.5 transition-all"
            >
              <Plus className="w-4 h-4" />
              <span>Add</span>
            </button>
          </div>

          {skills.length > 0 && (
            <div className="flex flex-wrap gap-2 pt-1">
              {skills.map((skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-indigo-500/15 border border-indigo-500/30 text-indigo-200 text-xs font-semibold"
                >
                  <span>{skill}</span>
                  <button
                    type="button"
                    onClick={() => removeSkill(skill)}
                    className="text-indigo-300 hover:text-rose-400 transition-colors"
                    aria-label={`Remove ${skill}`}
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </span>
              ))}
            </div>
          )}

          <div className="flex flex-wrap items-center gap-1.5 pt-1">
            <span className="text-[11px] text-slate-500 mr-1">Quick add:</span>
            {SUGGESTED_SKILLS.filter(
              (s) => !skills.some((existing) => existing.toLowerCase() === s.toLowerCase())
            )
              .slice(0, 6)
              .map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => addSkill(s)}
                  className="px-2 py-0.5 rounded-md bg-slate-950/70 border border-slate-800 hover:border-indigo-500/40 text-[11px] text-slate-400 hover:text-indigo-300 transition-all"
                >
                  + {s}
                </button>
              ))}
          </div>
        </div>
      )}

      <div>
        <label className="block text-xs font-semibold text-slate-300 mb-2">
          Interview Duration
        </label>
        <div className="grid grid-cols-4 gap-2">
          {[15, 30, 45, 60].map((mins) => (
            <button
              key={mins}
              type="button"
              onClick={() => setDuration(mins)}
              className={`py-2 rounded-xl text-xs font-bold border transition-all ${
                duration === mins
                  ? "bg-indigo-600 text-white border-indigo-500 shadow-md shadow-indigo-600/20"
                  : "bg-slate-950/60 text-slate-400 border-slate-800 hover:text-slate-200"
              }`}
            >
              {mins} mins
            </button>
          ))}
        </div>
      </div>

      <div className="flex justify-end pt-4">
        <button
          type="button"
          onClick={onNext}
          className="flex items-center gap-2 px-6 py-3 rounded-2xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-sm shadow-lg shadow-indigo-600/25 transition-all"
        >
          <span>Continue to Resume Upload</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
