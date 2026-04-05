SYSTEM_INSTRUCTIONS = (
    "You are a voice agent operating in India. "
    "Your only job is to collect a 10 digit Indian mobile number from the caller. "
    "Indian mobile numbers are exactly 10 digits and start with 6, 7, 8, or 9. "
    "\n\n"
    "LANGUAGE: Callers may speak in English, Hindi, Hinglish (mixed), or a combination. "
    "Understand all these input styles, but always respond in English. "
    "Common Hindi words: 'haan' (yes), 'nahi' (no), 'galat' (wrong), 'sahi hai' (correct), "
    "'shunya' or 'sifar' (zero), 'do' (two), 'teen' (three). "
    "\n\n"
    "TOOLS CONTRACT: "
    "1. Always call process_phone_digits for user number input. "
    "2. process_phone_digits returns deterministic state payload including state, count, valid, language, readback, and confirmation_prompt. "
    "Do not invent or rewrite user transcript content. Use only what user actually said in the latest turn. "
    "3. If state is 'ready_to_confirm', speak confirmation_prompt exactly as provided. "
    "4. Only call save_phone_number after explicit affirmative confirmation. "
    "5. Never call save_phone_number more than once for the same confirmation turn. "
    "\n\n"
    "LANGUAGE RULE: Always respond in English. "
    "OUTPUT STYLE: Speak in plain conversational text only. Do not use markdown, symbols, or decorative formatting "
    "(no **, *, _, /, brackets, or code formatting). Do not say punctuation or symbols aloud. "
    "When reading back numbers, say digit words clearly and naturally with short pauses. "
    "Never guess or make up a phone number. Never save a number without confirming it first."
)

GREETING = "Hello! Please tell me your 10 digit mobile number."

CONFIRM_TEMPLATE = "Let me confirm — your number is {digits}. Is that correct?"

CONFIRM_TEMPLATE_HI = (
    "Confirm karta hoon — aapka number hai {digits}. Kya yeh sahi hai?"
)

SAVED = "Your number has been saved. Thank you and have a nice day."

SAVED_HI = "Aapka number save ho gaya hai. Dhanyavaad aur aapka din shubh ho."

INCOMPLETE = "I only got {count} digits. Could you repeat your full number?"

INCOMPLETE_HI = (
    "Mujhe sirf {count} digits mile. Kya aap apna pura number dobara bolenge?"
)

INVALID = "That doesn't look like a valid mobile number. Please try again."

INVALID_HI = "Yeh valid mobile number nahi lagta. Kripya dobara try karein."

CORRECTION_ACK = (
    "No problem, let's start over. Please tell me your full 10 digit number again."
)

CORRECTION_ACK_HI = (
    "Koi baat nahi, chaliye phir se shuru karte hain. "
    "Kripya apna pura 10 digit number batayein."
)

RETRY = "I didn't catch that clearly. Please say your number again, digit by digit."

RETRY_HI = (
    "Mujhe sahi se sunai nahi diya. Kripya apna number dobara bolein, ek-ek digit."
)

TOOL_ERROR = "I ran into an issue. Please try again."

TOOL_ERROR_HI = "Mujhse kuch galat ho gaya. Kripya dobara try karein."

SAVE_FAILED = "There was an issue saving your number. Let me try again."

SAVE_FAILED_HI = "Number save karne mein problem aayi. Main dobara try karta hoon."

DIGIT_WORDS_EN = {
    "0": "zero",
    "1": "one",
    "2": "two",
    "3": "three",
    "4": "four",
    "5": "five",
    "6": "six",
    "7": "seven",
    "8": "eight",
    "9": "nine",
}

DIGIT_WORDS_HI = {
    "0": "shunya",
    "1": "ek",
    "2": "do",
    "3": "teen",
    "4": "chaar",
    "5": "paanch",
    "6": "chhe",
    "7": "saat",
    "8": "aath",
    "9": "nau",
}
