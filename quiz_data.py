"""
quiz_data.py - questions for the cybersecurity awareness quiz.

Each question: the question text, the choices, the index of the right answer,
and an explanation shown after the quiz.
"""

QUESTIONS = [
    {
        "q": "Which of these links really belongs to State Bank of India?",
        "choices": ["sbi.co.in.kyc-update.com", "onlinesbi.sbi", "sbi-online-verify.xyz", "www-sbi.co.in.net"],
        "answer": 1,
        "why": "Read the name just before the first single '/'. Only 'onlinesbi.sbi' is owned by SBI. "
               "In the others the real owner is kyc-update.com, sbi-online-verify.xyz and co.in.net.",
    },
    {
        "q": "A link shows a padlock (https). What does that prove?",
        "choices": ["The site is safe and genuine", "The connection is encrypted, nothing more",
                    "The government has verified it", "It cannot have viruses"],
        "answer": 1,
        "why": "https only means the data is scrambled on the way. Most phishing sites today also have https.",
    },
    {
        "q": "You get an SMS: 'Your electricity will be cut tonight. Call 98xxxxxx01 now.' What should you do?",
        "choices": ["Call the number quickly", "Pay using the link in the SMS",
                    "Ignore the SMS and check on the official app or office", "Forward it to friends"],
        "answer": 2,
        "why": "Urgency and fear are classic tricks. Real companies don't threaten you by SMS from a personal number.",
    },
    {
        "q": "Someone on WhatsApp says they sent you money and asks you to 'enter UPI PIN to receive'. This is:",
        "choices": ["Normal - you need a PIN to receive money", "A scam - a UPI PIN is only needed to SEND money",
                    "Safe if the amount is small", "Safe if they are on your contacts"],
        "answer": 1,
        "why": "You never need your UPI PIN or to scan a QR code to RECEIVE money. Entering it sends money out.",
    },
    {
        "q": "What does 'https://www.google.com@login-check.ru' actually open?",
        "choices": ["google.com", "login-check.ru", "Both sites", "Nothing, it is broken"],
        "answer": 1,
        "why": "Browsers ignore everything before '@' in the address. The real site is login-check.ru.",
    },
    {
        "q": "Which link is most likely a typosquatting (spelling trick) site?",
        "choices": ["amazon.in", "flipkart.com", "paypa1.com", "github.com"],
        "answer": 2,
        "why": "'paypa1' uses the number 1 instead of the letter l to look like 'paypal'.",
    },
    {
        "q": "A bank 'officer' calls and asks for the OTP to 'stop a wrong transaction'. You should:",
        "choices": ["Share it - they are from the bank", "Share only half of it",
                    "Never share it; hang up and call the number on your card", "Share it if they know your name"],
        "answer": 2,
        "why": "No bank, police or company will ever ask for your OTP. Scammers often know your name and bank already.",
    },
    {
        "q": "An email from 'HR' says 'download Salary_Revision.apk to see your hike'. What is the risk?",
        "choices": ["None, it is an HR file", "An .apk is an app that can read your SMS/OTPs and steal money",
                    "It will only use mobile data", "It is risky only on iPhones"],
        "answer": 1,
        "why": "Fake .apk apps are one of the biggest fraud methods in India. Install apps only from Play Store / App Store.",
    },
    {
        "q": "Which is the strongest password?",
        "choices": ["Sai@2004", "password123", "Blue-Tiger-Rain-Lamp-72", "qwerty!@#"],
        "answer": 2,
        "why": "Long passphrases of random words are strong and easy to remember. Names and birth years are guessed first.",
    },
    {
        "q": "What does two-factor authentication (2FA) do?",
        "choices": ["Makes your password twice as long", "Needs a second proof (like an app code) besides the password",
                    "Logs you in on two devices", "Backs up your account"],
        "answer": 1,
        "why": "Even if someone steals your password, they still need your phone or authenticator code.",
    },
    {
        "q": "You scanned a QR code on a parking meter and it opened a payment page. What should you check first?",
        "choices": ["The colour of the page", "The website address that opened",
                    "Nothing, QR codes are always safe", "Your phone battery"],
        "answer": 1,
        "why": "Scammers stick fake QR codes over real ones ('quishing'). Always read the address before paying.",
    },
    {
        "q": "You lost money to an online fraud in India. What is the right first step?",
        "choices": ["Wait a week to see if it comes back", "Call 1930 or report at cybercrime.gov.in immediately",
                    "Post about it on social media", "Reply to the scammer"],
        "answer": 1,
        "why": "1930 is the national cyber fraud helpline. Reporting within the first hours gives the best chance to freeze the money.",
    },
]
