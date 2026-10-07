"""Generate the MINDTRACE synthetic training dataset.

IMPORTANT: every row produced here is SYNTHETIC. Messages are composed from
hand-written phrase banks so the baseline model has multi-label training data.
Metrics measured on this data describe performance on synthetic text only and
must not be presented as real-world benchmark results (blueprint section 14).

Usage (from the project root):
    python data/scripts/generate_dataset.py --n 4000 --seed 42
Output:
    data/processed/mindtrace_synthetic.csv
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Paraphrase banks per technique. Deliberately broader than the rule patterns so
# the statistical model learns wording the regexes do not cover.
TECHNIQUE_PHRASES: dict[str, list[str]] = {
    "fomo": [
        "Don't miss out on this.", "You'll regret it if you skip this.", "Everyone else is getting in while you wait.",
        "This is a once-in-a-lifetime chance.", "Don't get left behind.", "Last chance to be part of it.",
        "Others are already profiting - don't be the one who missed it.", "Opportunities like this never come back.",
        "Imagine watching everyone else win while you sat it out.", "Don't be the only one without it.",
        "People who waited last time are still kicking themselves.", "You do not want to look back and wish you had joined.",
    ],
    "urgency": [
        "Act now.", "Respond immediately.", "This expires in 2 hours.", "Today only!", "Hurry, time is running out.",
        "You must complete this within 24 hours.", "Do it right away.", "Don't wait another minute.",
        "The deadline is tonight at midnight.", "Final reminder: action required today.", "Reply ASAP.",
        "The window closes in 30 minutes.", "Offer ends at 6 PM sharp.", "Time-sensitive: please handle this now.",
    ],
    "scarcity": [
        "Only 3 spots left.", "Limited stock available.", "While supplies last.", "Almost sold out!",
        "Just a handful of seats remain.", "Prices will go up tomorrow.", "Only 5 units remaining at this price.",
        "This batch is nearly gone.", "We can only accept 10 more members.", "Very few invitations are left.",
        "Once these are gone, they're gone for good.",
    ],
    "fear_appeal": [
        "Your account will be suspended.", "Your card has been compromised.", "We detected unauthorized access to your account.",
        "Your data is at risk.", "You could lose all your savings.", "Hackers may already have your password.",
        "Your device is infected with a virus.", "Your account has been locked for security reasons.",
        "Your files will be permanently deleted.", "Your identity may have been stolen.", "Your service will be disconnected.",
    ],
    "guilt": [
        "If you really cared, you would help.", "After everything I've done for you, this is the least you could do.",
        "You're letting the whole team down.", "I'm so disappointed in you.", "How could you ignore this?",
        "A real friend would not say no.", "You owe us this much.", "Everyone is suffering because of you.",
        "I thought you were better than this.", "Don't be selfish about it.",
    ],
    "flattery": [
        "Smart people like you recognise a good deal.", "Someone as talented as you deserves this.",
        "You're clearly a savvy investor.", "As one of our most valued customers, you deserve the best.",
        "You have excellent taste.", "Only someone with your intelligence would understand this.",
        "You're brilliant at spotting opportunities.",
    ],
    "social_proof": [
        "Thousands of people have already joined.", "Everyone is switching to it.", "Millions of customers trust us.",
        "Your neighbours are already using it.", "Most people in your area have signed up.", "It's trending everywhere right now.",
        "Over 50,000 investors are already in.", "All your friends are doing it.", "9 out of 10 users recommend it.",
        "It's the best-selling plan this year.",
    ],
    "authority": [
        "This is an official notice from your bank.", "The Income Tax Department requires your response.",
        "Doctors recommend this treatment.", "Our security team has flagged your account.", "This message is from the RBI compliance desk.",
        "Experts agree this is the best choice.", "Approved by government officials.", "Your system administrator requires this.",
        "The police cyber cell has opened a case.", "Certified by leading financial analysts.",
    ],
    "status": [
        "Only serious investors are invited.", "Join an elite circle of winners.", "This is for the top 1% only.",
        "Successful people already know about this.", "Don't settle for being average.", "VIP members get first access.",
        "Be one of the few who make it.", "Ordinary people will never understand this.",
    ],
    "threat": [
        "Failure to comply will result in legal action.", "We will report you to the authorities.",
        "Unless you pay, your account will be closed.", "You will face serious consequences.",
        "Or else we will cancel your service permanently.", "Ignore this and you will be fined.",
        "We will be forced to take action against you.", "Non-payment will lead to arrest.",
    ],
    "emotional_pressure": [
        "Please, I'm begging you.", "Think of your family.", "Only you can save them.", "I'm desperate and have no one else.",
        "Imagine how heartbroken they will be.", "The children are suffering right now.", "You are my only hope.",
        "I really, really need you to do this.",
    ],
    "repetition": [
        "Buy now, buy now, buy now!", "Act fast. Act fast. Act fast!", "Free, free, free - totally free!",
        "Win big! Win big! Win big!", "Urgent urgent urgent!!!", "Now now now, don't wait!",
    ],
    "excessive_certainty": [
        "Guaranteed results.", "100% risk-free.", "It never fails.", "Everyone knows this is the truth.",
        "There is absolutely no doubt about it.", "This is proven beyond question.", "Zero risk, guaranteed profit.",
        "It's a fact, plain and simple.", "This always works, no exceptions.",
    ],
    "reward_appeal": [
        "You've won a cash prize!", "Claim your free gift.", "Double your money in a week.", "Earn Rs. 50,000 from home.",
        "Get a huge bonus today.", "Congratulations, you are our lucky winner!", "Enjoy 10x returns on your investment.",
        "Receive a free iPhone.", "Unlock exclusive cashback rewards.", "Make passive income effortlessly.",
    ],
    "personalization_pressure": [
        "You have been specially selected.", "This offer is only for you.", "Dear valued customer,",
        "We picked you personally for this invitation.", "Your exclusive personal code is waiting.",
        "We noticed you haven't claimed your reward.", "You've been pre-approved just for you.",
    ],
}

# Scenario: (intent, target_action, domain, core sentences, compatible techniques)
SCENARIOS = [
    ("request_credentials", "DISCLOSE", "banking", [
        "Log in here to verify your account.", "Reply with the OTP we just sent you.", "Confirm your password to keep access.",
        "Enter your PIN and card details to continue.", "Share your login credentials with our support team.",
    ], ["urgency", "fear_appeal", "authority", "threat", "personalization_pressure"]),
    ("request_personal_info", "DISCLOSE", "banking", [
        "Update your KYC details now.", "Send us your Aadhaar and PAN card number.", "Verify your identity by sharing your date of birth.",
        "Provide your bank account number for verification.", "Confirm your address and personal details.",
    ], ["urgency", "fear_appeal", "authority", "threat", "personalization_pressure"]),
    ("request_money", "PAY", "commerce", [
        "Pay the processing fee to release your parcel.", "Transfer the amount to the account below.", "Send the payment via UPI.",
        "Buy gift cards and share the codes with me.", "Donate whatever you can today.",
    ], ["urgency", "threat", "emotional_pressure", "guilt", "authority", "reward_appeal"]),
    ("make_purchase", "BUY", "commerce", [
        "Order yours today.", "Buy the new edition now.", "Add it to your cart before checkout closes.",
        "Grab this deal at 50% off.", "Shop the collection now.",
    ], ["urgency", "scarcity", "fomo", "social_proof", "flattery", "reward_appeal", "repetition", "excessive_certainty"]),
    ("persuade", "INVEST", "financial", [
        "Invest in this stock now.", "Put your savings into this crypto token.", "Open a trading account and deposit today.",
        "Buy shares before the market moves.", "Join our investment plan.",
    ], ["fomo", "urgency", "scarcity", "status", "social_proof", "flattery", "excessive_certainty", "reward_appeal"]),
    ("click_link", "CLICK", "general", [
        "Click the link below.", "Tap here to claim.", "Visit the page to see the details.", "Follow this link to continue.",
    ], ["urgency", "reward_appeal", "personalization_pressure", "fear_appeal", "scarcity"]),
    ("share_information", "SHARE", "social", [
        "Share this with everyone you know.", "Forward this message to 10 friends.", "Repost this before it gets deleted.",
        "Spread the word today.",
    ], ["fear_appeal", "social_proof", "excessive_certainty", "urgency", "guilt"]),
    ("change_behavior", "COMPLY", "workplace", [
        "You should stay late and finish this tonight.", "You need to work this weekend.", "Take on the extra project.",
        "Cancel your leave and come in tomorrow.",
    ], ["guilt", "urgency", "threat", "flattery", "social_proof"]),
    ("persuade", "BELIEVE", "social", [
        "This is what they don't want you to know.", "Anyone who disagrees doesn't understand the facts.",
        "Wake up and see the truth.", "The mainstream media is hiding this.",
    ], ["excessive_certainty", "social_proof", "status", "fear_appeal", "repetition"]),
    ("threaten", "PAY", "general", [
        "Pay the outstanding amount.", "Clear your dues immediately.", "Settle the penalty today.",
    ], ["threat", "authority", "urgency", "fear_appeal"]),
    ("recruit", "RESPOND", "workplace", [
        "Apply now to join our team.", "Reply YES to start working from home.", "Join us as a partner.",
    ], ["reward_appeal", "scarcity", "urgency", "social_proof", "flattery", "excessive_certainty"]),
    ("promote", "BUY", "commerce", [
        "Introducing our new product.", "Check out our latest app.", "Try our new service today.",
    ], ["social_proof", "fomo", "scarcity", "flattery", "excessive_certainty", "reward_appeal"]),
]

BENIGN = [
    ("inform", "NONE", [
        "Your appointment is scheduled for {day} at {time}.", "The meeting has been moved to {day} at {time}.",
        "Your order has been shipped and will arrive on {day}.", "The office will be closed on {day} for maintenance.",
        "Reminder: the team lunch is on {day}.", "Your subscription renews on {day}.", "The library will open at {time} tomorrow.",
        "Minutes from today's meeting are attached.", "The report is now available on the shared drive.",
        "Your flight is confirmed for {day} at {time}.", "Class will start ten minutes later than usual on {day}.",
    ]),
    ("request_information", "RESPOND", [
        "Could you share the slides from {day}'s session?", "Can you let me know if {time} works for you?",
        "What time does the workshop start on {day}?", "Do you know where the spare keys are?",
        "Could you confirm the venue for {day}?", "Can you send me the updated budget when you get a chance?",
    ]),
    ("entertain", "NONE", [
        "Haha, that video was hilarious.", "Saw a funny meme today, sending it later lol.", "That joke at dinner was so good.",
    ]),
    ("make_purchase", "BUY", [
        "Our store has a new spring collection available.", "The cafe now serves breakfast until {time}.",
        "You can order the book from our website if you're interested.",
    ]),
    ("click_link", "CLICK", [
        "Here is the link to the shared document: https://docs.example.com/notes", "The recording is available at https://www.example.org/talk",
    ]),
    ("share_information", "SHARE", [
        "Feel free to share the event details with anyone who might be interested.", "Please pass this newsletter on if you found it useful.",
    ]),
]
SUFFIXES = ["", " Thanks!", " Let me know if you have questions.", " Have a great day.", " Please arrive a few minutes early.", " Best regards."]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "next week", "the 14th"]
TIMES = ["9 AM", "10:30 AM", "2 PM", "4:15 PM", "noon"]
URLS = ["http://secure-verify-account.xyz/login", "bit.ly/3kx9Qz", "http://192.168.10.5/kyc", "www.paypa1-support.top/verify", "https://tinyurl.com/claim-now"]

EMOTION_OF = {
    "fear_appeal": "fear", "threat": "fear", "urgency": "fear", "guilt": "guilt", "emotional_pressure": "sadness",
    "reward_appeal": "excitement", "fomo": "excitement", "status": "excitement", "flattery": "joy", "authority": "trust",
    "social_proof": "trust", "excessive_certainty": "trust", "scarcity": "excitement", "personalization_pressure": "trust",
    "repetition": "excitement",
}
SEVERITY = {"threat": 3, "fear_appeal": 3, "urgency": 2, "fomo": 2, "guilt": 2, "scarcity": 1.5, "authority": 1.5, "emotional_pressure": 1.5,
            "excessive_certainty": 1.5, "reward_appeal": 1.5, "status": 1, "social_proof": 1, "flattery": 1, "personalization_pressure": 1, "repetition": 0.5}
SENSITIVE = {"DISCLOSE": 3, "PAY": 2.5, "INVEST": 2, "CLICK": 1, "BUY": 0.5}


def risk_level(techniques: list[str], action: str, has_bad_url: bool) -> str:
    s = sum(SEVERITY[t] for t in techniques) + (SENSITIVE.get(action, 0) if techniques else 0) + (2 if has_bad_url else 0)
    if s < 1:
        return "LOW"
    if s < 3:
        return "MODERATE"
    if s < 6:
        return "ELEVATED"
    if s < 9:
        return "HIGH"
    return "CRITICAL"


def fill(t: str, rng: random.Random) -> str:
    return t.format(day=rng.choice(DAYS), time=rng.choice(TIMES))


def make_manipulative(rng: random.Random) -> dict:
    intent, action, _domain, cores, compatible = rng.choice(SCENARIOS)
    k = rng.choices([1, 2, 3, 4], weights=[30, 35, 25, 10])[0]
    techniques = rng.sample(compatible, min(k, len(compatible)))
    parts = [rng.choice(TECHNIQUE_PHRASES[t]) for t in techniques]
    parts.insert(rng.randrange(len(parts) + 1), rng.choice(cores))
    bad_url = action in ("CLICK", "DISCLOSE", "PAY") and rng.random() < 0.35
    text = " ".join(parts)
    if bad_url:
        text += " " + rng.choice(URLS)
    if rng.random() < 0.15:
        text = text.upper() if rng.random() < 0.3 else text.replace(".", "!")
    emotions = [EMOTION_OF[t] for t in techniques]
    emotion = max(set(emotions), key=emotions.count)
    return {
        "text": text, "technique_labels": "|".join(sorted(techniques)), "intent": intent, "emotion": emotion,
        "target_action": action, "risk_level": risk_level(techniques, action, bad_url), "source": "synthetic",
    }


def make_benign(rng: random.Random) -> dict:
    intent, action, templates = rng.choice(BENIGN)
    text = fill(rng.choice(templates), rng) + rng.choice(SUFFIXES)
    return {"text": text, "technique_labels": "", "intent": intent, "emotion": "neutral", "target_action": action,
            "risk_level": "LOW", "source": "synthetic"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4000)
    ap.add_argument("--benign-ratio", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "processed" / "mindtrace_synthetic.csv")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    rows, seen = [], set()
    attempts = 0
    while len(rows) < args.n and attempts < args.n * 20:
        attempts += 1
        row = make_benign(rng) if rng.random() < args.benign_ratio else make_manipulative(rng)
        if row["text"] in seen:
            continue
        seen.add(row["text"])
        rows.append(row)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} synthetic rows to {args.out}")


if __name__ == "__main__":
    main()
