import hashlib
from functools import lru_cache
from deep_translator import GoogleTranslator
import asyncio

# LRU Cache for translations (stores up to 2048 entries to save RAM)
@lru_cache(maxsize=2048)
def _cached_translate(text: str, target: str, source: str = "auto") -> str:
    """Synchronous cached call. Wrapped in async executor to not block."""
    try:
        # Use GoogleTranslator from deep_translator
        translator = GoogleTranslator(source=source, target=target)
        result = translator.translate(text)
        return result
    except Exception as e:
        print(f"⚠️ Translation error: {e}")
        return f"[Error: {e}]"

async def translate_text(text: str, target: str, source: str = "auto") -> str:
    """Async wrapper for translation with caching."""
    if not text or not text.strip():
        return "I can't translate empty messages."
    
    # If text is just a mention or empty, return as-is
    if len(text.strip()) < 2:
        return text
    
    # Run the cached function in an executor to avoid blocking the event loop
    loop = asyncio.get_running_loop()
    try:
        result = await loop.run_in_executor(None, _cached_translate, text, target, source)
        return result
    except Exception as e:
        print(f"⚠️ Translation failed: {e}")
        return f"❌ Translation failed: {str(e)}"