
import { useCallback, useEffect, useMemo, useState } from "react";
import "./App.css";
import WellnessLibrary from "./WellnessLibrary";

const API_URL = "http://127.0.0.1:5000";
const HISTORY_KEY = "stressSenseHistory";
const MAX_HISTORY = 50;

const resources = {
  breathing:
    "https://www.nhs.uk/mental-health/self-help/guides-tools-and-activities/breathing-exercises-for-stress/",
  relaxation:
    "https://www.heart.org/en/healthy-living/healthy-lifestyle/stress-management/meditation-and-mindfulness-videos",
  who: "https://www.who.int/publications/i/item/9789240003927",
};

const recommendationSets = {
  Low: {
    title: "Keep building healthy routines",
    description:
      "Your current score is in the low range. Keep noticing which everyday habits help you feel comfortable.",
    actions: [
      "Keep a regular sleep and wake-up routine where possible.",
      "Take short movement breaks that feel comfortable for you.",
      "Continue checking in with yourself instead of focusing on one score alone.",
    ],
    videos: [
      {
        title: "Guided breathing and relaxation exercises",
        description:
          "Explore short guided exercises from Ireland's Health Service Executive (HSE). Choose an exercise that feels comfortable.",
        url: "https://www2.hse.ie/mental-health/self-help/balancing-stress/exercises/",
      },
      {
        title: "Meditation for beginners",
        description:
          "A beginner-friendly guide to starting a simple meditation practice.",
        url: "https://www.nhs.uk/every-mind-matters/mental-wellbeing-tips/how-to-meditate-for-beginners/",
      },
    ],
  },
  Normal: {
    title: "Maintain your balance",
    description:
      "Use small, repeatable habits to support your everyday wellbeing.",
    actions: [
      "Try a gentle breathing exercise for a few minutes.",
      "Take a screen break and stretch if you have been sitting for a long time.",
      "Notice whether sleep, activity, or daily routines affect how you feel.",
    ],
    videos: [
      {
        title: "Breathing and relaxation guidance",
        description:
          "Learn practical ways to approach breathing and relaxation exercises from NHS inform.",
        url: "https://www.nhsinform.scot/healthy-living/mental-wellbeing/breathing-and-relaxation-exercises/tips-for-doing-breathing-and-relaxation-exercises/",
      },
      {
        title: "Mindfulness practice guide",
        description:
          "Explore mindfulness and simple ways to bring attention to the present moment.",
        url: "https://health.nih.gov/health-topics-a-z/mindfulness",
      },
    ],
  },
  Moderate: {
    title: "Make room for a reset",
    description:
      "If you feel tense or tired, try one manageable activity and observe how you feel afterwards.",
    actions: [
      "Pause for a few minutes and try comfortable, unforced breathing.",
      "If possible, take a gentle walk or stretch away from your screen.",
      "Check whether recent sleep changes or daily demands may be worth addressing.",
    ],
    videos: [
      {
        title: "Guided meditation and mindfulness videos",
        description:
          "Explore meditation and mindfulness resources from the American Heart Association.",
        url: "https://www.heart.org/en/healthy-living/healthy-lifestyle/stress-management/meditation-and-mindfulness-videos",
      },
      {
        title: "WHO stress management guide",
        description:
          "A practical guide with exercises for coping with stress. Choose a section and work through it at your own pace.",
        url: "https://www.who.int/publications/i/item/9789240003927",
      },
    ],
  },
  High: {
    title: "Prioritize a gentle reset",
    description:
      "A high score is a prompt to check in with yourself, not a diagnosis. Choose support that feels manageable.",
    actions: [
      "Move to a comfortable, quieter place if possible and take a short pause.",
      "Try a gentle relaxation exercise only if it feels comfortable; stop if you feel unwell or uncomfortable.",
      "Consider talking with someone you trust or a qualified health professional if distress continues or affects daily life.",
    ],
    videos: [
      {
        title: "Relaxation and breathing exercises",
        description:
          "Browse guided breathing and relaxation suggestions from NHS inform and choose one that feels suitable.",
        url: "https://www.nhsinform.scot/healthy-living/mental-wellbeing/breathing-and-relaxation-exercises/tips-for-doing-breathing-and-relaxation-exercises/",
      },
      {
        title: "Meditation and sleep guidance",
        description:
          "Learn how meditation may fit into a calmer bedtime routine, without treating it as a guaranteed solution.",
        url: "https://www.nhs.uk/every-mind-matters/mental-wellbeing-tips/how-to-fall-asleep-faster-and-sleep-better/how-can-meditation-help-with-sleep/",
      },
    ],
  },
};

function getWellnessScore(values) {
  const feelingScores = {
    Calm: 0,
    Good: 0,
    Okay: 5,
    Tired: 12,
    Tense: 25,
    Overwhelmed: 35,
  };

  let score = feelingScores[values.feeling] ?? 5;

  const sleep = Number(values.sleepHours);
  const heartRate = Number(values.heartRate);
  const activity = values.activity ?? "Light activity";

  if (Number.isFinite(sleep) && sleep >= 0 && sleep <= 24) {
    if (sleep < 5) {
      score += 15;
    } else if (sleep < 7) {
      score += 8;
    }
  }

  const isActive =
    activity === "Walking" || activity === "Exercise";

  if (
    !isActive &&
    Number.isFinite(heartRate) &&
    heartRate >= 30 &&
    heartRate <= 220
  ) {
    if (heartRate >= 100) {
      score += 30;
    } else if (heartRate >= 95) {
      score += 15;
    } else if (heartRate >= 85) {
      score += 8;
    }
  }

  return Math.round(Math.max(0, Math.min(100, score)));
}

function getLevel(score) {
  if (score <= 25) return "Low";
  if (score <= 50) return "Normal";
  if (score <= 75) return "Moderate";
  return "High";
}

function safeNumber(value, fallback = 0) {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

function formatDate(value) {
  if (!value) return "Unknown time";

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Unknown time";

  return date.toLocaleString([], {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function readHistory() {
  try {
    const saved = localStorage.getItem(HISTORY_KEY);
    const parsed = saved ? JSON.parse(saved) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveHistory(items) {
  try {
    localStorage.setItem(
      HISTORY_KEY,
      JSON.stringify(items.slice(0, MAX_HISTORY))
    );
  } catch (error) {
    console.warn("Unable to save stress history:", error);
  }
}

function getScore(entry) {
  if (!entry) return null;

  const value = Number(entry.wellnessScore ?? entry.score);
  return Number.isFinite(value) ? value : null;
}

function getEntryValue(entry, keys, fallback = "Not recorded") {
  for (const key of keys) {
    if (entry?.[key] !== undefined && entry?.[key] !== null) {
      return entry[key];
    }
  }

  return fallback;
}

function MiniChart({ values = [], labels = [], title = "Trend" }) {
  const parsedValues = values.map((value) => {
    if (value === null || value === undefined || value === "") {
      return null;
    }

    const number = Number(value);
    return Number.isFinite(number) ? number : null;
  });

  const validValues = parsedValues.filter((value) => value !== null);
  const hasData = validValues.length > 0;

  const dataMin = hasData ? Math.min(...validValues) : 0;
  const dataMax = hasData ? Math.max(...validValues) : 1;

  // Give constant values a visible bar without forcing every chart to 0-100.
  const padding = dataMax === dataMin
    ? Math.max(Math.abs(dataMax) * 0.1, 1)
    : (dataMax - dataMin) * 0.15;

  const minValue = Math.max(0, dataMin - padding);
  const maxValue = dataMax + padding;
  const range = maxValue - minValue || 1;

  return (
    <section className="panel chart-panel">
      <h3>{title}</h3>

      {!hasData ? (
        <p className="muted">
          No data available for this input yet. Complete a stress check to
          start building this chart.
        </p>
      ) : (
        <>
          <p className="muted">
            Showing {validValues.length} available reading(s).
          </p>

          <div className="mini-chart">
            {parsedValues.map((value, index) => {
              const height = value === null
                ? 0
                : Math.max(5, ((value - minValue) / range) * 100);

              return (
                <div
                  className="chart-column"
                  key={`${labels[index] ?? "check"}-${index}`}
                >
                  <span className="chart-value">
                    {value === null ? "—" : Number(value.toFixed(2))}
                  </span>

                  <div className="chart-bar-track">
                    {value !== null && (
                      <div
                        className="chart-bar"
                        style={{ height: `${height}%` }}
                        title={`${title}: ${Number(value.toFixed(2))}`}
                      />
                    )}
                  </div>

                  <span className="chart-label">
                    {labels[index] ?? `Check ${index + 1}`}
                  </span>
                </div>
              );
            })}
          </div>
        </>
      )}
    </section>
  );
}

function VideoPlayer({ video }) {
  return (
    <article className="recommendation-card">
      <h4>{video.title}</h4>
      <p>{video.description}</p>
      <a
        className="recommendation-link"
        href={video.url}
        target="_blank"
        rel="noreferrer"
      >
        Open guided resource <span aria-hidden="true">↗</span>
      </a>
    </article>
  );
}

function StressTriggerDetective({ history, latest }) {
  const [showDetails, setShowDetails] = useState(true);

  const analysis = useMemo(() => {
    if (!latest || history.length < 2) {
      return {
        ready: false,
        title: "Your detective is getting ready",
        message:
          "Complete at least two stress checks to compare your latest inputs with your previous check.",
        changes: [],
        observations: [],
      };
    }

    const latestIndex = history.findIndex(
      (entry) =>
        (latest.id && entry.id === latest.id) ||
        (latest.timestamp && entry.timestamp === latest.timestamp)
    );

    const previous =
      latestIndex >= 0 ? history[latestIndex + 1] : history[1];

    if (!previous) {
      return {
        ready: false,
        title: "One more check needed",
        message:
          "Your latest check is saved. Complete another check to compare changes.",
        changes: [],
        observations: [],
      };
    }

    const currentScore = getScore(latest);
    const previousScore = getScore(previous);
    const changes = [];

    function compareNumber(label, currentKeys, previousKeys, unit = "") {
      const currentRaw = getEntryValue(latest, currentKeys, null);
      const previousRaw = getEntryValue(previous, previousKeys, null);

      if (
        currentRaw === null ||
        previousRaw === null ||
        currentRaw === "Not recorded" ||
        previousRaw === "Not recorded"
      ) {
        return;
      }

      const currentValue = Number(currentRaw);
      const previousValue = Number(previousRaw);

      if (
        !Number.isFinite(currentValue) ||
        !Number.isFinite(previousValue)
      ) {
        return;
      }

      const difference = currentValue - previousValue;
      if (difference === 0) return;

      changes.push({
        label,
        before: `${previousValue}${unit}`,
        after: `${currentValue}${unit}`,
        direction: difference > 0 ? "up" : "down",
        explanation:
          difference > 0
            ? `${label} increased by ${Math.abs(difference)}${unit}.`
            : `${label} decreased by ${Math.abs(difference)}${unit}.`,
      });
    }

    compareNumber(
      "Heart rate",
      ["heartRate", "hr"],
      ["heartRate", "hr"],
      " bpm"
    );
    compareNumber(
      "Sleep",
      ["sleepHours", "sleep"],
      ["sleepHours", "sleep"],
      " hours"
    );
    compareNumber(
      "Temperature",
      ["temperature", "temp"],
      ["temperature", "temp"],
      "°"
    );
    compareNumber("EDA", ["eda"], ["eda"]);
    compareNumber(
      "HRV",
      ["hrv", "heartRateVariability"],
      ["hrv", "heartRateVariability"]
    );

    const currentFeeling = getEntryValue(latest, ["feeling"], null);
    const previousFeeling = getEntryValue(previous, ["feeling"], null);

    if (
      currentFeeling &&
      previousFeeling &&
      currentFeeling !== previousFeeling
    ) {
      changes.push({
        label: "Self-reported feeling",
        before: String(previousFeeling),
        after: String(currentFeeling),
        direction: "changed",
        explanation: `Your reported feeling changed from ${previousFeeling} to ${currentFeeling}.`,
      });
    }

    const currentActivity = getEntryValue(latest, ["activity"], null);
    const previousActivity = getEntryValue(previous, ["activity"], null);

    if (
      currentActivity &&
      previousActivity &&
      currentActivity !== previousActivity
    ) {
      changes.push({
        label: "Activity",
        before: String(previousActivity),
        after: String(currentActivity),
        direction: "changed",
        explanation: `Your activity changed from ${previousActivity} to ${currentActivity}.`,
      });
    }

    const scoreDifference =
      currentScore !== null && previousScore !== null
        ? currentScore - previousScore
        : null;

    const observations = [];

    if (scoreDifference !== null && scoreDifference > 0) {
      observations.push(
        `Your wellness score rose by ${Math.round(scoreDifference)} points compared with the previous check.`
      );
    } else if (scoreDifference !== null && scoreDifference < 0) {
      observations.push(
        `Your wellness score fell by ${Math.abs(Math.round(scoreDifference))} points compared with the previous check.`
      );
    } else if (scoreDifference === 0) {
      observations.push(
        "Your wellness score stayed the same as your previous check."
      );
    }

    observations.push(
      changes.length > 0
        ? "The input changes below happened between checks. They are possible patterns to review, not proof of a cause."
        : "No comparable input changes were found. Try checking again later with the same fields filled in."
    );

    return {
      ready: true,
      title:
        scoreDifference !== null && scoreDifference > 0
          ? "Changes to review"
          : scoreDifference !== null && scoreDifference < 0
            ? "What changed since your last check?"
            : "Your latest pattern",
      message: `Comparing ${formatDate(previous.timestamp)} with ${formatDate(latest.timestamp)}.`,
      changes,
      observations,
      currentScore,
      previousScore,
      scoreDifference,
    };
  }, [history, latest]);

  return (
    <section className="panel std-trigger-detective">
      <div className="std-section-heading">
        <div>
          <p className="eyebrow">PATTERN REVIEW</p>
          <h2>🕵️ Stress Trigger Detective</h2>
          <p className="std-muted">
            Find changes that happened alongside your latest wellness score.
          </p>
        </div>

        <button
          className="secondary-button"
          type="button"
          onClick={() => setShowDetails((current) => !current)}
          aria-expanded={showDetails}
        >
          {showDetails ? "Hide details" : "Show details"}
        </button>
      </div>

      <div className="std-detective-intro">
        <span className="std-detective-icon" aria-hidden="true">
          🔎
        </span>
        <div>
          <h3>{analysis.title}</h3>
          <p>{analysis.message}</p>
        </div>
      </div>

      {showDetails && (
        <>
          {!analysis.ready ? (
            <p className="std-muted">{analysis.message}</p>
          ) : (
            <>
              <div className="std-summary-grid">
                <div className="std-stat-card">
                  <span>Previous score</span>
                  <strong>
                    {analysis.previousScore ?? "—"}
                    {analysis.previousScore !== null ? "%" : ""}
                  </strong>
                </div>

                <div className="std-stat-card">
                  <span>Latest score</span>
                  <strong>
                    {analysis.currentScore ?? "—"}
                    {analysis.currentScore !== null ? "%" : ""}
                  </strong>
                </div>

                <div className="std-stat-card">
                  <span>Score difference</span>
                  <strong>
                    {analysis.scoreDifference === null
                      ? "—"
                      : `${analysis.scoreDifference > 0 ? "+" : ""}${Math.round(
                          analysis.scoreDifference
                        )}`}
                  </strong>
                </div>
              </div>

              <div className="std-observations">
                {analysis.observations.map((observation, index) => (
                  <p key={index}>
                    <span aria-hidden="true">•</span> {observation}
                  </p>
                ))}
              </div>

              <h3 className="std-subheading">What changed?</h3>

              {analysis.changes.length === 0 ? (
                <p className="std-muted">
                  No changed input values were available for comparison.
                  Complete both checks with the same fields to make the review
                  more useful.
                </p>
              ) : (
                <div className="std-change-list">
                  {analysis.changes.map((change, index) => (
                    <article
                      className="std-change"
                      key={`${change.label}-${index}`}
                    >
                      <div className="std-change-top">
                        <strong>{change.label}</strong>
                        <span
                          className={`std-change-indicator ${change.direction}`}
                        >
                          {change.direction === "up"
                            ? "↑ Increased"
                            : change.direction === "down"
                              ? "↓ Decreased"
                              : "↔ Changed"}
                        </span>
                      </div>

                      <div className="std-change-values">
                        <div>
                          <span>Previous</span>
                          <strong>{change.before}</strong>
                        </div>
                        <span
                          className="std-change-arrow"
                          aria-hidden="true"
                        >
                          →
                        </span>
                        <div>
                          <span>Latest</span>
                          <strong>{change.after}</strong>
                        </div>
                      </div>

                      <p>{change.explanation}</p>
                    </article>
                  ))}
                </div>
              )}

              <div className="std-detective-action">
                <h3>What you can do next</h3>
                <ul>
                  {analysis.changes.some((change) =>
                    /sleep/i.test(change.label)
                  ) ? (
                    <li>
                      Sleep changed between these checks. Consider whether
                      your sleep routine or rest may need attention.
                    </li>
                  ) : null}

                  {analysis.changes.some((change) =>
                    /activity|exercise|movement/i.test(change.label)
                  ) ? (
                    <li>
                      Your activity input changed. Consider a comfortable
                      movement break or rest, depending on how you feel.
                    </li>
                  ) : null}

                  {analysis.changes.some((change) =>
                    /feeling|mood|emotion/i.test(change.label)
                  ) ? (
                    <li>
                      Your reported feeling changed. Take a moment to note
                      what was happening around the time of this check.
                    </li>
                  ) : null}

                  {analysis.changes.some((change) =>
                    /heart.?rate|hrv|eda|temperature/i.test(change.label)
                  ) ? (
                    <li>
                      One or more body readings changed. Readings can vary
                      for many reasons; rest comfortably and check the
                      device fit before repeating a measurement.
                    </li>
                  ) : null}

                  {analysis.changes.length === 0 ? (
                    <li>
                      Keep recording checks when convenient. More entries
                      may help you notice whether a pattern repeats.
                    </li>
                  ) : (
                    <li>
                      Try one manageable wellness activity and record
                      another check later if you wish.
                    </li>
                  )}
                </ul>
              </div>

              <p className="std-small-note">
                Important: this feature compares saved entries only. It cannot
                confirm the cause of stress or provide a medical diagnosis.
                Heart rate and other readings can change for many reasons.
              </p>
            </>
          )}
        </>
      )}
    </section>
  );
}

function TrendDetector({ history }) {
  const entries = [...history]
    .filter((entry) => getScore(entry) !== null)
    .slice(0, 7)
    .reverse();

  if (entries.length < 2) {
    return (
      <section className="panel">
        <h2>📈 Stress Trend &amp; Pattern Detector</h2>
        <p className="muted">
          Complete at least two checks to see how your wellness score changes.
        </p>
      </section>
    );
  }

  const firstScore = getScore(entries[0]);
  const lastScore = getScore(entries[entries.length - 1]);
  const difference = lastScore - firstScore;

  let trendMessage =
    "Your score has stayed about the same across these checks.";

  if (difference > 5) {
    trendMessage =
      "Your wellness score has increased across these checks. Review your recent inputs and consider a comfortable break.";
  } else if (difference < -5) {
    trendMessage =
      "Your wellness score has decreased across these checks. Notice which routines have been helpful.";
  }

  return (
    <section className="panel">
      <p className="eyebrow">RECENT PATTERN</p>
      <h2>📈 Stress Trend &amp; Pattern Detector</h2>
      <p>{trendMessage}</p>
      <p className="muted">
        This compares saved wellness scores; it does not prove a cause.
      </p>
    </section>
  );
}

function BreathingTimer() {
  const [seconds, setSeconds] = useState(120);
  const [running, setRunning] = useState(false);
  const [remaining, setRemaining] = useState(120);

  useEffect(() => {
    if (!running) return undefined;

    const timer = window.setInterval(() => {
      setRemaining((current) => {
        if (current <= 1) {
          window.clearInterval(timer);
          setRunning(false);
          return 0;
        }

        return current - 1;
      });
    }, 1000);

    return () => window.clearInterval(timer);
  }, [running]);

  const reset = () => {
    setRunning(false);
    setRemaining(seconds);
  };

  const minutes = Math.floor(remaining / 60);
  const restSeconds = remaining % 60;

  return (
    <article className="recommendation-card">
      <h3>🌬️ Breathing Break</h3>
      <p>
        Breathe gently and comfortably. Do not force deep breaths or hold your
        breath.
      </p>

      <div className="timer-display">
        {String(minutes).padStart(2, "0")}:
        {String(restSeconds).padStart(2, "0")}
      </div>

      <div className="button-row">
        <button
          type="button"
          className="primary-button"
          onClick={() => setRunning((current) => !current)}
          disabled={remaining === 0}
        >
          {running ? "Pause" : "Start"}
        </button>

        <button type="button" className="secondary-button" onClick={reset}>
          Reset
        </button>
      </div>

      <label className="field-label" htmlFor="breathing-duration">
        Duration
      </label>
      <select
        id="breathing-duration"
        value={seconds}
        onChange={(event) => {
          const nextSeconds = Number(event.target.value);
          setSeconds(nextSeconds);
          setRemaining(nextSeconds);
          setRunning(false);
        }}
      >
        <option value={60}>1 minute</option>
        <option value={120}>2 minutes</option>
        <option value={180}>3 minutes</option>
      </select>
    </article>
  );
}

function OfflineExercise() {
  const [selected, setSelected] = useState("stretch");

  const exercises = {
    stretch: {
      title: "Gentle stretch",
      steps: [
        "Sit or stand in a comfortable position.",
        "Relax your shoulders.",
        "Gently move your neck within a comfortable range.",
        "Stop if you feel pain or dizziness.",
      ],
    },
    grounding: {
      title: "5–4–3–2–1 grounding",
      steps: [
        "Notice five things you can see.",
        "Notice four things you can feel.",
        "Notice three things you can hear.",
        "Notice two things you can smell.",
        "Notice one thing you can taste or one comfortable breath.",
      ],
    },
    pause: {
      title: "Mindful pause",
      steps: [
        "Put your device down if it is convenient.",
        "Notice your feet touching the floor.",
        "Relax your shoulders and hands.",
        "Choose one small task to do next.",
      ],
    },
  };

  const exercise = exercises[selected];

  return (
    <article className="recommendation-card">
      <h3>🧘 Offline Exercise Studio</h3>
      <p>These simple activities work without opening a video.</p>

      <label className="field-label" htmlFor="offline-exercise">
        Choose an activity
      </label>
      <select
        id="offline-exercise"
        value={selected}
        onChange={(event) => setSelected(event.target.value)}
      >
        <option value="stretch">Gentle stretch</option>
        <option value="grounding">5–4–3–2–1 grounding</option>
        <option value="pause">Mindful pause</option>
      </select>

      <h4>{exercise.title}</h4>
      <ol>
        {exercise.steps.map((step, index) => (
          <li key={index}>{step}</li>
        ))}
      </ol>
    </article>
  );
}

function WellnessCompanion({ latest }) {
  const [question, setQuestion] = useState("understand");

  const answers = {
    understand: `Your current wellness score is ${latest.wellnessScore}%, in the ${latest.level} range. This is an experimental wellness indicator, not a medical measurement.`,
    now:
      "Try a small action that feels comfortable: drink water, stretch gently, step away from your screen, or take a short pause.",
    relax:
      "Try a gentle breathing exercise or grounding activity. Stop if it makes you uncomfortable.",
    sleep:
      "Keep a regular sleep schedule where possible. Reduce late-night screen use if it helps you relax.",
    heart:
      "Heart rate can change due to movement, emotions, caffeine, and many other factors. One reading cannot identify the cause.",
    study:
      "Try a 25-minute study block followed by a short break. Pick one small task instead of thinking about everything at once.",
  };

  return (
    <section className="panel wellness-companion">
      <p className="eyebrow">PERSONAL WELLNESS SUPPORT</p>
      <h2>💚 Your Wellness Companion</h2>
      <p className="muted">
        Simple, offline guidance based on your latest check.
      </p>

      <div className="companion-result">
        <span>Latest wellness score</span>
        <strong>{latest.wellnessScore}%</strong>
        <span>{latest.level} range</span>
      </div>

      <label className="field-label" htmlFor="companion-question">
        What would you like help with?
      </label>
      <select
        id="companion-question"
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
      >
        <option value="understand">Understand my result</option>
        <option value="now">What can I do now?</option>
        <option value="relax">How can I relax?</option>
        <option value="sleep">Improve my sleep routine</option>
        <option value="heart">Understand heart-rate changes</option>
        <option value="study">Manage study pressure</option>
      </select>

      <p className="companion-answer">{answers[question]}</p>
    </section>
  );
}

function RecentChecks({ history }) {
  if (history.length === 0) {
    return (
      <section className="panel">
        <h2>🗂️ Recent Checks</h2>
        <p className="muted">Your completed checks will appear here.</p>
      </section>
    );
  }

  return (
    <section className="panel">
      <div className="section-heading">
        <div>
          <p className="eyebrow">YOUR SAVED CHECKS</p>
          <h2>🗂️ Wellness Timeline</h2>
        </div>
        <span className="history-count">{history.length} saved</span>
      </div>

      <div className="history-list">
        {history.slice(0, 10).map((entry, index) => (
          <article
            className="history-item"
            key={entry.id ?? entry.timestamp ?? index}
          >
            <div>
              <strong>{entry.level ?? "Check"}</strong>
              <p className="muted">{formatDate(entry.timestamp)}</p>
            </div>

            <div className="history-score">{getScore(entry) ?? "—"}%</div>
          </article>
        ))}
      </div>
    </section>
  );
}

export default function App() {
  const [form, setForm] = useState({
    heartRate: 80,
    eda: 0.3,
    temperature: 33,
    hrv: 50,
    sleepHours: 7,
    activity: "Light activity",
    feeling: "Okay",
  });

  const [history, setHistory] = useState(() => readHistory());
  const [latest, setLatest] = useState(() => {
    const saved = readHistory();
    return saved.length > 0 ? saved[0] : null;
  });

  const [backendStatus, setBackendStatus] = useState("Checking connection...");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const wellnessScore = useMemo(() => getWellnessScore(form), [form]);
  const wellnessLevel = getLevel(wellnessScore);

  useEffect(() => {
    let active = true;

    async function checkBackend() {
      try {
        const response = await fetch(`${API_URL}/api/health`);
        if (!response.ok) throw new Error("Backend health check failed");

        if (active) setBackendStatus("Backend connected");
      } catch {
        if (active) {
          setBackendStatus(
            "Backend unavailable — start the Flask server to predict"
          );
        }
      }
    }

    checkBackend();

    return () => {
      active = false;
    };
  }, []);

  const updateField = useCallback((event) => {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));
  }, []);

  async function handlePrediction(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setSuccess("");

    try {
      const payload = {
        heartRate: Number(form.heartRate),
        eda: Number(form.eda),
        temperature: Number(form.temperature),
        hrv: Number(form.hrv),
        sleepHours: Number(form.sleepHours),
        activity: form.activity,
        feeling: form.feeling,
      };

      const response = await fetch(`${API_URL}/api/predict`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          result.error ||
            result.message ||
            "Prediction failed. Check your Flask backend."
        );
      }

      const modelPrediction =
        result.prediction ??
        result.stress_prediction ??
        result.stress ??
        result.label ??
        "Prediction received";

      const modelProbability =
        result.probability ??
        result.stress_probability ??
        result.confidence ??
        null;

      const score = getWellnessScore(form);
      const level = getLevel(score);

      const entry = {
        id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
        timestamp: new Date().toISOString(),
        heartRate: Number(form.heartRate),
        eda: Number(form.eda),
        temperature: Number(form.temperature),
        hrv: Number(form.hrv),
        sleepHours: Number(form.sleepHours),
        activity: form.activity,
        feeling: form.feeling,
        wellnessScore: score,
        level,
        modelPrediction,
        modelProbability,
      };

      const updatedHistory = [entry, ...history].slice(0, MAX_HISTORY);

      setHistory(updatedHistory);
      setLatest(entry);
      saveHistory(updatedHistory);
      setSuccess("Stress check completed and saved.");
    } catch (predictionError) {
      setError(
        `${predictionError.message} Your form values are still available.`
      );
    } finally {
      setLoading(false);
    }
  }

  function clearHistory() {
    const confirmed = window.confirm(
      "Delete all saved StressSense checks from this browser?"
    );

    if (!confirmed) return;

    setHistory([]);
    setLatest(null);

    try {
      localStorage.removeItem(HISTORY_KEY);
    } catch (storageError) {
      console.warn("Could not clear history:", storageError);
    }

    setSuccess("Saved checks cleared.");
    setError("");
  }

  const chartEntries = [...history]
    .filter((entry) => getScore(entry) !== null)
    .slice(0, 7)
    .reverse();

  const chartValues = chartEntries.map((entry) => getScore(entry));
  const scoreComparison = (() => {
    const validHistory = [...history]
      .filter((entry) => getScore(entry) !== null)
      .sort(
        (a, b) =>
          new Date(b.timestamp).getTime() -
          new Date(a.timestamp).getTime()
      );

    if (validHistory.length < 2) return null;

    const latestScore = getScore(validHistory[0]);
    const previousScore = getScore(validHistory[1]);
    const difference = latestScore - previousScore;

    return {
      latestScore,
      previousScore,
      difference,
      direction:
        difference > 0 ? "up" : difference < 0 ? "down" : "same",
    };
  })();

  const chartLabels = chartEntries.map((entry) =>
    new Date(entry.timestamp).toLocaleDateString([], {
      month: "short",
      day: "numeric",
    })
  );

  const currentRecommendations =
    recommendationSets[wellnessLevel];

  return (
    <main className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">PERSONAL WELLNESS DASHBOARD</p>
          <h1>
            StressSense <span>AI</span>
          </h1>
          <p className="header-subtitle">
            Understand your patterns. Take a comfortable next step.
          </p>
        </div>

        <div className="backend-indicator">
          <span className="status-dot" />
          {backendStatus}
        </div>
      </header>

      <section className="dashboard-intro">
        <div>
          <h2>Your wellness, made easier to understand</h2>
          <p>
            Enter your current sensor and personal context values, then run a
            check to view the model response and wellness insights.
          </p>
        </div>
        <div className="intro-icon" aria-hidden="true">
          💚
        </div>
      </section>

      <div className="dashboard-grid">
        <section className="panel sensor-panel">
          <p className="eyebrow">INPUT DATA</p>
          <h2>🩺 Stress Check</h2>
          <p className="muted">
            Enter available readings. Use real sensor readings when you have
            them; otherwise, treat manual values as a demonstration.
          </p>

          <form onSubmit={handlePrediction}>
            <div className="form-grid">
              <label className="field">
                <span>Heart rate (bpm)</span>
                <small className="muted">
                  Heartbeats per minute. Use your measured reading.
                </small>
                <input
                  type="number"
                  name="heartRate"
                  min="30"
                  max="220"
                  step="1"
                  value={form.heartRate}
                  onChange={updateField}
                  required
                />
              </label>

              <label className="field">
                <span>EDA</span>
                <small className="muted">
                  Electrodermal activity. Use the original unit from your
                  sensor or dataset.
                </small>
                <input
                  type="number"
                  name="eda"
                  min="0"
                  step="0.01"
                  value={form.eda}
                  onChange={updateField}
                  required
                />
              </label>

              <label className="field">
                <span>Skin temperature (°C)</span>
                <small className="muted">
                  Use the skin-temperature reading in degrees Celsius.
                </small>
                <input
                  type="number"
                  name="temperature"
                  min="20"
                  max="45"
                  step="0.1"
                  value={form.temperature}
                  onChange={updateField}
                  required
                />
              </label>

              <label className="field">
                <span>HRV</span>
                <small className="muted">
                  Heart rate variability. Check your device or dataset for
                  the measurement unit.
                </small>
                <input
                  type="number"
                  name="hrv"
                  min="0"
                  step="0.1"
                  value={form.hrv}
                  onChange={updateField}
                  required
                />
              </label>

              <label className="field">
                <span>Sleep (hours)</span>
                <small className="muted">
                  Total sleep duration in hours.
                </small>
                <input
                  type="number"
                  name="sleepHours"
                  min="0"
                  max="24"
                  step="0.5"
                  value={form.sleepHours}
                  onChange={updateField}
                  required
                />
              </label>

              <label className="field">
                <span>Current activity</span>
                <select
                  name="activity"
                  value={form.activity}
                  onChange={updateField}
                >
                  <option>Resting</option>
                  <option>Light activity</option>
                  <option>Studying</option>
                  <option>Working</option>
                  <option>Walking</option>
                  <option>Exercise</option>
                </select>
              </label>

              <label className="field full-width">
                <span>How are you feeling?</span>
                <select
                  name="feeling"
                  value={form.feeling}
                  onChange={updateField}
                >
                  <option>Calm</option>
                  <option>Good</option>
                  <option>Okay</option>
                  <option>Tired</option>
                  <option>Tense</option>
                  <option>Overwhelmed</option>
                </select>
              </label>
            </div>

            <div className="preview-score">
              <div>
                <span>Estimated wellness score</span>
                <strong>{wellnessScore}%</strong>
              </div>
              <span
                className={`level-pill level-${wellnessLevel.toLowerCase()}`}
              >
                {wellnessLevel}
              </span>
            </div>

            <p className="small-note">
              This preview is calculated from simple rules using your form
              values. It is separate from the Flask model prediction.
            </p>

            <button
              type="submit"
              className="primary-button full-button"
              disabled={loading}
            >
              {loading ? "Analyzing..." : "Analyze Stress"}
            </button>
          </form>

          {error && <p className="message error-message">{error}</p>}
          {success && <p className="message success-message">{success}</p>}
        </section>

        <section className="panel result-panel">
          <p className="eyebrow">LATEST RESULT</p>
          <h2>📊 Your Wellness Overview</h2>

          {latest ? (
            <>
              {scoreComparison ? (
                <div className="panel" style={{ marginBottom: "16px" }}>
                  <p className="eyebrow">SCORE COMPARISON</p>
                  <div style={{
                    display: "flex",
                    justifyContent: "space-between",
                    gap: "12px",
                    flexWrap: "wrap"
                  }}>
                    <div>
                      <span>Previous check</span>
                      <h3>{scoreComparison.previousScore}%</h3>
                    </div>
                    <div>
                      <span>Latest saved check</span>
                      <h3>{scoreComparison.latestScore}%</h3>
                    </div>
                    <div>
                      <span>
                        {scoreComparison.direction === "up"
                          ? "↑ Increased"
                          : scoreComparison.direction === "down"
                            ? "↓ Decreased"
                            : "→ No change"}
                      </span>
                      <h3>
                        {scoreComparison.difference > 0 ? "+" : ""}
                        {scoreComparison.difference} points
                      </h3>
                    </div>
                  </div>
                  <p className="small-note">
                    This compares your two latest saved app scores. A change
                    is not a medical assessment or proof that stress changed.
                  </p>
                </div>
              ) : (
                <p className="small-note">
                  Complete one more stress check to compare your score with
                  your previous check.
                </p>
              )}

              <div className="result-score">
                <div
                  className="score-ring"
                  style={{
                    "--score-angle": `${(wellnessScore / 100) * 360}deg`,
                  }}
                >
                  <div className="score-ring-inner">
                    <strong>{wellnessScore}%</strong>
                    <span>Wellness score</span>
                  </div>
                </div>
              </div>

              <div className="result-level">
                <span>Wellness range</span>
                <strong
                  className={`level-text level-${wellnessLevel.toLowerCase()}`}
                >
                  {wellnessLevel}
                </strong>
              </div>

              <div className="result-details">
                <div>
                  <span>Model response</span>
                  <strong>{String(latest.modelPrediction)}</strong>
                </div>
                <div>
                  <span>Heart rate</span>
                  <strong>{latest.heartRate} bpm</strong>
                </div>
                <div>
                  <span>Reported feeling</span>
                  <strong>{latest.feeling}</strong>
                </div>
                <div>
                  <span>Recorded at</span>
                  <strong>{formatDate(latest.timestamp)}</strong>
                </div>
              </div>

              <p className="small-note">
                The wellness range and the Flask model output are separate
                indicators. Neither is a medical diagnosis.
              </p>
            </>
          ) : (
            <div className="empty-state">
              <span aria-hidden="true">🌿</span>
              <h3>Your results will appear here</h3>
              <p>
                Complete a stress check to view the model response, wellness
                score, recommendations, and pattern review.
              </p>
            </div>
          )}
        </section>
      </div>

      <section className="dashboard-grid charts-grid">
        <MiniChart
          title="📈 Wellness Score Trend"
          values={chartValues}
          labels={chartLabels}
        />

        <MiniChart
          title="Heart Rate Trend (bpm)"
          values={chartEntries.map((entry) => safeNumber(entry.heartRate))}
          labels={chartLabels}
        />

        <MiniChart
          title="Sleep Hours Trend"
          values={chartEntries.map((entry) => safeNumber(entry.sleepHours))}
          labels={chartLabels}
        />

        <MiniChart
          title="EDA Trend"
          values={chartEntries.map((entry) => entry.eda)}
          labels={chartLabels}
        />

        <MiniChart
          title="HRV Trend (ms)"
          values={chartEntries.map((entry) => entry.hrv)}
          labels={chartLabels}
        />

        <MiniChart
          title="Temperature Trend"
          values={chartEntries.map((entry) => entry.temperature)}
          labels={chartLabels}
        />



        <section className="panel">
          <p className="eyebrow">INPUT SNAPSHOT</p>
          <h2>🧩 Current Context</h2>

          <div className="context-list">
            <div>
              <span>Feeling</span>
              <strong>{form.feeling}</strong>
            </div>
            <div>
              <span>Activity</span>
              <strong>{form.activity}</strong>
            </div>
            <div>
              <span>Sleep</span>
              <strong>{form.sleepHours} hours</strong>
            </div>
            <div>
              <span>Heart rate</span>
              <strong>{form.heartRate} bpm</strong>
            </div>
          </div>

          <p className="small-note">
            Context helps you reflect on your readings; it does not prove what
            caused a change.
          </p>
        </section>
      </section>

      <TrendDetector history={history} />

      <StressTriggerDetective history={history} latest={latest} />

      {latest && <WellnessCompanion latest={latest} />}

      <section className="panel recommendations-section">
        <p className="eyebrow">PERSONALIZED SUPPORT</p>
        <h2>🌱 Wellness Recommendations</h2>
        <p>{currentRecommendations.description}</p>

        <div className="recommendation-grid">
          <article className="recommendation-card">
            <h3>{currentRecommendations.title}</h3>
            <ul>
              {currentRecommendations.actions.map((action, index) => (
                <li key={index}>{action}</li>
              ))}
            </ul>
            <a
              className="recommendation-link"
              href={resources.breathing}
              target="_blank"
              rel="noreferrer"
            >
              Read breathing guidance ↗
            </a>
          </article>

          {currentRecommendations.videos.map((video) => (
            <VideoPlayer key={video.title} video={video} />
          ))}
        </div>
      </section>

      <WellnessLibrary latest={latest} />

      <section className="panel exercise-section">
        <p className="eyebrow">TAKE A SHORT BREAK</p>
        <h2>🧘 Your Exercise Space</h2>
        <p className="muted">
          Choose a simple activity that feels comfortable. You can use these
          tools offline.
        </p>

        <div className="recommendation-grid">
          <BreathingTimer />
          <OfflineExercise />
        </div>
      </section>

      <RecentChecks history={history} />

      <section className="panel history-management">
        <div>
          <h3>Manage saved checks</h3>
          <p className="muted">
            StressSense keeps up to {MAX_HISTORY} recent checks in this browser
            for trend comparisons.
          </p>
        </div>

        <button
          type="button"
          className="secondary-button danger-button"
          onClick={clearHistory}
          disabled={history.length === 0}
        >
          Clear saved history
        </button>
      </section>

      <footer className="app-footer">
        <p>
          StressSense AI is a student wellness-support prototype. Its scores
          and recommendations are experimental and are not a substitute for
          professional medical advice.
        </p>
      </footer>
    </main>
  );
}
