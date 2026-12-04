
from pathlib import Path
import re
import shutil

app = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup_dir = Path(r"D:\StressSenseAI_Backups")
backup_dir.mkdir(parents=True, exist_ok=True)

if not app.exists():
    raise FileNotFoundError(f"App.jsx not found: {app}")

source = app.read_text(encoding="utf-8")

# Preserve another copy immediately before editing.
shutil.copy2(
    app,
    backup_dir / "App.jsx_before_guidance_script"
)

# Replace only the recommendation data.
recommendations = r'''const recommendationSets = {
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
};'''

source, count = re.subn(
    r"const recommendationSets\s*=\s*\{.*?\n\};",
    recommendations,
    source,
    count=1,
    flags=re.S,
)
if count != 1:
    raise RuntimeError(
        "Could not safely locate recommendationSets. App.jsx was not updated."
    )

# Make the Detective's next steps respond to the changed inputs.
action_block = r'''<div className="std-detective-action">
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
              </div>'''

source, count = re.subn(
    r'<div className="std-detective-action">.*?</div>',
    action_block,
    source,
    count=1,
    flags=re.S,
)
if count != 1:
    raise RuntimeError(
        "Could not safely locate the Detective action block. "
        "The original App.jsx remains unchanged."
    )

# The cards link to guided resources, not only video-search results.
source = source.replace("Find video", "Open guided resource")

app.write_text(source, encoding="utf-8")
print("SUCCESS: Recommendation guidance and Detective next steps updated.")
print("Backup: D:\\StressSenseAI_Backups\\App.jsx_before_guidance_script")
