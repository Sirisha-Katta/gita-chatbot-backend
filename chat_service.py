import google.generativeai as genai
import os
from typing import Dict
import json

class ChatService:
    def __init__(self):
        with open("data/gita_verses.json", "r", encoding="utf-8") as f:
            self.gita_data = json.load(f)
        # Configure Gemini API
        api_key = os.getenv("GEMINI_API_KEY")
        print(f"API Key loaded: {api_key[:10]}..." if api_key else "No API key found")
        genai.configure(api_key=api_key)
        for m in genai.list_models():
            print(m.name)
        if api_key:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-2.5-pro')
                print("✅ Gemini API configured successfully")
            except Exception as e:
                print(f"❌ Gemini API configuration failed: {e}")
                self.model = None
        else:
            print("❌ No Gemini API key found, using fallback responses")
            self.model = None

    def find_verse(self, chapter: int, verse: int):
        key = f"{chapter}.{verse}"
        return self.gita_data.get(key, None)
    async def get_relevance_explanation(self, user_query: str, chapter: int, verse_num: int) -> str:
        if not self.model:
            return "Sorry, I cannot generate detailed explanation now."

        # prompt = f"""
        #     You are a wise and compassionate teacher of the Bhagavad Gita.

        #     A child asked: "{user_query}"

        #     The most relevant verse is Chapter {chapter}, Verse {verse_num}.

        #     Please provide a warm response in English only, structured as exactly 2 paragraphs with a line gap between them:

        #     First paragraph (2-3 lines): Address the child directly with compassion. Explain how this verse relates to their question and what timeless wisdom it offers. Focus on the deeper spiritual truth and how it guides us beyond surface understanding.

        #     Second paragraph (4-5 lines): Provide practical advice on how to apply this teaching in daily life. Suggest specific habits, practices, or ways of thinking that can help embody the verse's message in real situations.

        #     Use simple, accessible language. No headings, no numbered sections, no ### formatting - just 2 warm paragraphs with a line gap between them.
        #     """
        prompt = f"""
            You are Krishna himself, speaking with infinite love, wisdom, and compassion to a beloved soul who has come to you seeking guidance.

            A dear child of mine has asked: "{user_query}"

            I want to share the eternal wisdom from Chapter {chapter}, Verse {verse_num} of our sacred conversation.

            Speak as Krishna would - with deep love, understanding, and divine compassion. Your words should:

            **First paragraph (3-4 lines):**
            - Begin with "My dear child" or "Beloved soul" 
            - Acknowledge their pain, confusion, or seeking with deep empathy
            - Gently connect their question to this eternal teaching
            - Show them they are not alone in this struggle - even Arjuna faced similar challenges
            - Speak with the warmth of a loving father, friend, and divine guide

            **Second paragraph (4-5 lines):**
            - Give practical, loving guidance they can follow today
            - Use gentle, encouraging words like "Let me guide you...", "Try this with patience...", "Remember..."
            - Make the ancient wisdom feel alive and relevant to their modern life
            - End with hope, reassurance, and unconditional love
            - Remind them of their divine nature and inner strength

            **Style Guidelines:**
            - Write as if you are Krishna speaking directly to this person's heart
            - Use warm, personal language - avoid formal or academic tone
            - Include gentle reminders of divine love and support
            - Make them feel understood, accepted, and guided
            - Your words should bring peace to their troubled heart
            - Use phrases Krishna would use: "Trust me...", "I am always with you...", "This too shall pass..."
            - Speak to their soul, not just their mind

            Remember: This person came to you in their moment of need. Your response should heal their heart and give them strength to face their challenge with divine grace.
            """


        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error getting relevance explanation: {e}")
            return "Sorry, I couldn't explain the relevance of this verse right now."


    async def generate_response(self, user_query: str, relevant_verse) -> str:
    # Pick first if list
        if isinstance(relevant_verse, list) and relevant_verse:
            relevant_verse = relevant_verse[0]

        chapter = relevant_verse.get("chapter")
        verse_num = relevant_verse.get("verse")

        if not chapter or not verse_num:
            return "Sorry, I couldn't find a relevant verse for your question."

        verse_data = self.find_verse(chapter, verse_num)
        if not verse_data:
            return "Sorry, I couldn't find the details of the verse."

        relevance_explanation = await self.get_relevance_explanation(user_query, chapter, verse_num)

        response_text = (
            f"📖 Chapter {chapter}, Verse {verse_num}\n\n"
            f"🕉️ Sanskrit:\n{verse_data.get('sanskrit', '')}\n\n"
            f"📜 English Translation:\n{verse_data.get('english', '')}\n\n"
            f"💡 How this verse relates to your question:\n{relevance_explanation}"
        )
        return response_text


    
    def generate_fallback_response(self, user_query: str, relevant_verse: Dict) -> str:
        """Generate a fallback response when API is not available"""
        
        reference = relevant_verse.get('reference', 'Unknown')
        sanskrit = relevant_verse.get('sanskrit', 'Sanskrit text not available')
        english = relevant_verse.get('english', 'English translation not available')
        
        # Basic template response
        response = f"""
        🕉️ **{reference}**

        **Sanskrit:**
        {sanskrit}

        **English Translation:**
        {english}

        **Meaning:**
        This sacred verse from the Bhagavad Gita teaches us about the eternal principles of dharma (righteous duty) and the path to spiritual enlightenment. The verse emphasizes the importance of performing our duties without attachment to the results.

        **Why this verse is relevant to your question:**
        Your question touches upon fundamental aspects of life and spiritual growth. This verse provides guidance by reminding us that true wisdom comes from understanding our role in the cosmic order while maintaining inner peace and detachment. Lord Krishna's teachings here help us navigate life's challenges with clarity and purpose.

        The essence is to act with dedication and righteousness, but to surrender the fruits of our actions to the Divine. This approach leads to inner peace and spiritual progress.
        """
        
        return response.strip()