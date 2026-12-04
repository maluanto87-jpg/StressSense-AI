
from pathlib import Path

src = Path(r"D:\StressSenseAI\frontend\src")
jsx = src / "WellnessLibrary.jsx"
css = src / "WellnessLibrary.css"

component = r'''import { useMemo, useState } from "react";
import "./WellnessLibrary.css";

const items = [
  { id: 1, title: "Breathing Exercises for Stress", description: "NHS breathing guidance for a simple relaxation break.", category: "Breathing", language: "English", minutes: 5, type: "Guide", url: "https://www.nhs.uk/mental-health/self-help/guides-tools-and-activities/breathing-exercises-for-stress/" },
  { id: 2, title: "Tamil Guided Breathing", description: "Search for Tamil guided breathing and relaxation videos.", category: "Breathing", language: "Tamil", minutes: 5, type: "Video search", url: "https://www.youtube.com/results?search_query=Tamil+guided+breathing+exercise+relaxation" },
  { id: 3, title: "Meditation and Mindfulness Videos", description: "Explore meditation and mindfulness resources.", category: "Meditation", language: "English", minutes: 5, type: "Video library", url: "https://www.heart.org/en/healthy-living/healthy-lifestyle/stress-management/meditation-and-mindfulness-videos" },
  { id: 4, title: "Tamil Guided Meditation", description: "Search for Tamil mindfulness and meditation sessions.", category: "Meditation", language: "Tamil", minutes: 10, type: "Video search", url: "https://www.youtube.com/results?search_query=Tamil+guided+mindfulness+meditation" },
  { id: 5, title: "How to Sleep Better", description: "Tips for building a healthier sleep routine.", category: "Sleep", language: "English", minutes: 10, type: "Guide", url: "https://www.nhs.uk/every-mind-matters/mental-wellbeing-tips/how-to-fall-asleep-faster-and-sleep-better/" },
  { id: 6, title: "Tamil Sleep Relaxation", description: "Search for Tamil guided sleep relaxation videos.", category: "Sleep", language: "Tamil", minutes: 10, type: "Video search", url: "https://www.youtube.com/results?search_query=Tamil+guided+sleep+relaxation" },
  { id: 7, title: "Student Exam Stress", description: "Explore guidance for coping with exam pressure.", category: "Student Stress", language: "English", minutes: 10, type: "Guide", url: "https://www.gov.uk/government/publications/coping-with-exam-pressure-a-guide-for-students" },
  { id: 8, title: "Tamil Exam Stress Support", description: "Search for Tamil student stress guidance.", category: "Student Stress", language: "Tamil", minutes: 10, type: "Video search", url: "https://www.youtube.com/results?search_query=Tamil+exam+stress+management+students" },
  { id: 9, title: "Beginner Gentle Yoga", description: "Find beginner-friendly gentle yoga sessions.", category: "Yoga", language: "English", minutes: 10, type: "Video search", url: "https://www.youtube.com/results?search_query=beginner+gentle+yoga+for+relaxation" },
  { id: 10, title: "Tamil Beginner Yoga", description: "Search for gentle beginner yoga in Tamil.", category: "Yoga", language: "Tamil", minutes: 10, type: "Video search", url: "https://www.youtube.com/results?search_query=beginner+gentle+yoga+Tamil" },
  { id: 11, title: "WHO Stress Management Guide", description: "A practical guide with exercises for coping with stress.", category: "Student Stress", language: "English", minutes: 10, type: "Guide", url: "https://www.who.int/westernpacific/publications/i/item/9789240003927" }
];

const categories = ["All", "Breathing", "Meditation", "Sleep", "Student Stress", "Yoga"];

export default function WellnessLibrary({ latest }) {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All");
  const [language, setLanguage] = useState("All");
  const [duration, setDuration] = useState("Any");

  const suggestedCategory = useMemo(() => {
    const feeling = latest?.feeling;
    const sleep = Number(latest?.sleepHours);
    if (feeling === "Tense" || feeling === "Overwhelmed") return "Breathing";
    if (feeling === "Tired" || (Number.isFinite(sleep) && sleep > 0 && sleep < 6)) return "Sleep";
    return "Meditation";
  }, [latest]);

  const suggestions = items.filter(item => item.category === suggestedCategory);

  const filtered = items.filter(item => {
    const term = search.trim().toLowerCase();
    const matchesText = !term || `${item.title} ${item.description} ${item.category}`.toLowerCase().includes(term);
    const matchesCategory = category === "All" || item.category === category;
    const matchesLanguage = language === "All" || item.language === language;
    const matchesDuration = duration === "Any" || (duration === "5" ? item.minutes <= 5 : item.minutes > 5);
    return matchesText && matchesCategory && matchesLanguage && matchesDuration;
  });

  const renderCard = item => (
    <article className="wl-card" key={item.id}>
      <span className="wl-tag">{item.category}</span>
      <h4>{item.title}</h4>
      <p>{item.description}</p>
      <small>{item.language} · {item.minutes} min · {item.type}</small>
      <a href={item.url} target="_blank" rel="noreferrer">Open resource ↗</a>
    </article>
  );

  return (
    <section className="panel wellness-library" id="wellness-library">
      <p className="eyebrow">YOUR WELLNESS RESOURCE HUB</p>
      <h2>Wellness Library</h2>
      <p className="muted">Explore supportive resources in Tamil and English. Suggestions are optional and are not medical advice.</p>

      <div className="wl-suggestions">
        <h3>Recommended for You</h3>
        <p className="muted">You could explore {suggestedCategory.toLowerCase()} resources based on your latest check-in. Choose what feels comfortable.</p>
        <div className="wl-grid">{suggestions.map(renderCard)}</div>
      </div>

      <h3 className="wl-library-heading">Explore All Resources</h3>
      <div className="wl-controls">
        <label>Search
          <input type="search" value={search} onChange={e => setSearch(e.target.value)} placeholder="Search breathing, sleep, yoga..." />
        </label>
        <label>Category
          <select value={category} onChange={e => setCategory(e.target.value)}>
            {categories.map(value => <option key={value}>{value}</option>)}
          </select>
        </label>
        <label>Language
          <select value={language} onChange={e => setLanguage(e.target.value)}>
            <option>All</option><option>Tamil</option><option>English</option>
          </select>
        </label>
        <label>Duration
          <select value={duration} onChange={e => setDuration(e.target.value)}>
            <option value="Any">Any duration</option>
            <option value="5">Up to 5 minutes</option>
            <option value="10">More than 5 minutes</option>
          </select>
        </label>
      </div>

      <p className="wl-count">{filtered.length} resource{filtered.length === 1 ? "" : "s"} found</p>
      {filtered.length ? <div className="wl-grid">{filtered.map(renderCard)}</div> : <p className="wl-empty">No matching resources. Try changing your search or filters.</p>}
      <p className="wl-disclaimer">Resources open on external websites. YouTube entries open search results, not individually verified videos. Stop any exercise that makes you uncomfortable.</p>
    </section>
  );
}
'''

styles = r'''.wellness-library { margin-top: 22px; }
.wl-suggestions { margin-top: 22px; }
.wl-library-heading { margin-top: 28px; }
.wl-controls { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin: 20px 0 12px; }
.wl-controls label { display: flex; flex-direction: column; gap: 7px; color: var(--muted); font-size: 13px; font-weight: 600; }
.wl-controls input, .wl-controls select { width: 100%; min-width: 0; padding: 11px 12px; border: 1px solid var(--border, #d9e2e2); border-radius: 10px; background: var(--surface, #fff); color: var(--text, #203033); font: inherit; }
.wl-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-top: 14px; }
.wl-card { display: flex; flex-direction: column; align-items: flex-start; min-width: 0; padding: 17px; border: 1px solid var(--border, #d9e2e2); border-radius: 14px; background: var(--surface, #fff); }
.wl-tag { display: inline-block; padding: 5px 9px; border-radius: 999px; background: var(--soft-teal, #e8f4f2); color: var(--teal, #19565a); font-size: 11px; font-weight: 700; }
.wl-card h4 { margin: 12px 0 7px; }
.wl-card p { margin: 0 0 12px; color: var(--muted); font-size: 13px; line-height: 1.65; }
.wl-card small { margin-top: auto; padding-top: 4px; color: var(--muted); font-size: 11px; }
.wl-card a { display: inline-flex; margin-top: 14px; color: var(--teal, #19565a); font-size: 13px; font-weight: 700; text-decoration: none; }
.wl-card a:hover { text-decoration: underline; }
.wl-count, .wl-empty, .wl-disclaimer { margin-top: 16px; color: var(--muted); font-size: 12px; line-height: 1.7; }
@media (max-width: 760px) { .wl-controls { grid-template-columns: repeat(2, minmax(0, 1fr)); } .wl-grid { grid-template-columns: 1fr; } }
@media (max-width: 420px) { .wl-controls { grid-template-columns: 1fr; } }
'''

for path in (jsx, css):
    if not path.exists():
        raise SystemExit(f"ERROR: Expected file not found: {path}")

jsx.write_text(component, encoding="utf-8")
css.write_text(styles, encoding="utf-8")

print("Wellness Library component and styles written.")
print(f"JSX: {jsx.stat().st_size} bytes")
print(f"CSS: {css.stat().st_size} bytes")
print("App.jsx and App.css were not changed.")
