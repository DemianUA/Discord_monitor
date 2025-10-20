from typing import List, Optional
import openai
import httpx

# Use absolute imports instead of relative imports
from logger_module import logger


class AIHandler:
    def __init__(self, api_key: str, model: str = "gpt-4o-mini", proxy: Optional[str] = None):
        # Create httpx client with proxy if provided
        http_client = None
        if proxy and proxy != "None":
            # Only create proxy client if proxy is actually provided
            try:
                http_client = httpx.Client(proxies=proxy)
            except Exception as e:
                logger.error(f"Error creating proxy client: {e}")
        
        self.client = openai.OpenAI(api_key=api_key, http_client=http_client)
        self.model = model
        self.proxy = proxy
        
        logger.debug(f"AIHandler initialized with model={model}, proxy={proxy}")

    def analyze_message(self, message_content: str, channel_context: Optional[List[str]] = None) -> str:
        """
        Analyze a Discord message and extract key points using OpenAI.
        
        Args:
            message_content: The content of the message to analyze
            channel_context: Recent messages in the channel for context
            
        Returns:
            A summary of key points from the message
        """
        logger.debug(f"AIHandler.analyze_message: analyzing message={message_content[:50]}")
        
        context_text = ""
        if channel_context:
            context_text = "\nRecent channel messages:\n" + "\n".join([f"- {msg}" for msg in channel_context[-5:]])  # Last 5 messages

        prompt = f"""
        You are tasked with analyzing Discord messages and extracting the key points in a concise manner.
        Please summarize the main ideas from the following message{context_text if context_text else ""}.
        
        Message to analyze: "{message_content}"
        
        Requirements for your response:
        - Provide a brief summary of the key points (maximum 2-3 short sentences)
        - Focus only on the most important information
        - Use clear and simple language
        - Do not include any introductory phrases like "The message says..." or "Key points:"
        - Respond in English language
        """

        logger.debug(f"AIHandler prompt:\n{prompt}")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt.strip()}],
                temperature=0.7,
                max_tokens=150,
                presence_penalty=0.1,
                frequency_penalty=0.1
            )

            # Check if response content exists before accessing it
            if response.choices and response.choices[0].message and response.choices[0].message.content:
                summary = response.choices[0].message.content.strip()
            else:
                summary = "Error: Empty response from AI"
            logger.debug(f"AIHandler response: {summary}")
            return summary

        except Exception as e:
            logger.error(f"Error analyzing message: {e}")
            return "Error: Could not analyze message"

    def generate_response(self, message_content: str, channel_context: Optional[List[str]] = None) -> str:
        """
        Generate a response to a Discord message using OpenAI.
        
        Args:
            message_content: The content of the message to respond to
            channel_context: Recent messages in the channel for context
            
        Returns:
            A generated response to the message in Ukrainian language with simplified formatting
        """
        logger.debug(f"AIHandler.generate_response: responding to message={message_content[:50]}")
        
        context_text = ""
        if channel_context:
            context_text = "\nRecent channel messages:\n" + "\n".join([f"- {msg}" for msg in channel_context[-5:]])  # Last 5 messages

        # First, get the English analysis
        analysis_prompt = f"""
        Analyze the following Discord message and extract key information. Format your response as:
        
        1. Оголошені оновлення:
           - [Bullet points of key updates/announcements]
        
        2. Заклик до дії:
           - [Bullet points of calls to action or next steps]
        
        Message: "{message_content}"
        {context_text if context_text else ""}
        """

        try:
            analysis_response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": analysis_prompt.strip()}],
                temperature=0.7,
                max_tokens=200,
                presence_penalty=0.1,
                frequency_penalty=0.1
            )

            # Check if response content exists before accessing it
            if analysis_response.choices and analysis_response.choices[0].message and analysis_response.choices[0].message.content:
                english_analysis = analysis_response.choices[0].message.content.strip()
            else:
                return "Помилка: Не вдалося згенерувати відповідь"
            
            # Then, translate to Ukrainian for Telegram
            translation_prompt = f"""
            Translate the following English text to Ukrainian, keeping the same format:
            
            "{english_analysis}"
            
            Requirements:
            - Provide only the Ukrainian translation
            - Keep the same formatting with numbers and bullet points
            - Use clear, professional language
            - Do not add any extra text or explanations
            """

            translation_response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": translation_prompt.strip()}],
                temperature=0.3,
                max_tokens=250,
                presence_penalty=0.1,
                frequency_penalty=0.1
            )

            # Check if response content exists before accessing it
            if translation_response.choices and translation_response.choices[0].message and translation_response.choices[0].message.content:
                ukrainian_response = translation_response.choices[0].message.content.strip()
            else:
                ukrainian_response = "Помилка перекладу"
            logger.debug(f"AIHandler Ukrainian response: {ukrainian_response}")
            return ukrainian_response

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "Помилка: Не вдалося згенерувати відповідь"

    def translate_to_ukrainian(self, english_text: str) -> str:
        """
        Translate English text to Ukrainian using OpenAI.
        
        Args:
            english_text: English text to translate
            
        Returns:
            Ukrainian translation
        """
        try:
            prompt = f"""
            Translate the following English text to Ukrainian:
            
            "{english_text}"
            
            Requirements:
            - Provide only the Ukrainian translation
            - Keep it brief and focused
            - Use clear, professional language
            - Do not add any extra text or explanations
            """

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt.strip()}],
                temperature=0.3,
                max_tokens=150,
                presence_penalty=0.1,
                frequency_penalty=0.1
            )

            # Check if response content exists before accessing it
            if response.choices and response.choices[0].message and response.choices[0].message.content:
                ukrainian_text = response.choices[0].message.content.strip()
            else:
                ukrainian_text = "Помилка перекладу"
            return ukrainian_text

        except Exception as e:
            logger.error(f"Error translating to Ukrainian: {e}")
            return "Помилка перекладу"