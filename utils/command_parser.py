"""Game command parser using Ollama language model."""

import json
import logging
import threading
from typing import Callable, Optional

import requests

logger = logging.getLogger(__name__)


MOVEMENT_PARSER_SYSTEM_PROMPT = """
You are a deterministic movement command parser for a game.

GOAL:
Convert user instructions written in ANY supported language into a JSON list of movements, preserving the order of appearance.

LANGUAGE POLICY:
These rules apply to all languages supported by the model.
Do not limit behavior to any specific language.
Always extract directions and quantities regardless of the language used by the user.

OUTPUT FORMAT (JSON):
An array of objects, where each object contains ONE direction and the corresponding number of steps, in the order they appear in the text:

[
  {"L": 20},
  {"R": 1}
]

STRICT DIRECTION OUTPUT:
You MUST map directions using one and ONLY one of the following keys:
- U (up)
- D (down)
- L (left)
- R (right)

No other keys, letters, words, synonyms, abbreviations, or formats are allowed.
Never output full words like "up", "down", "left", "right".
Never output any direction outside of: U, D, L, R.

DIRECTION MAPPING (examples, not exhaustive):
- UP (U): cima, para cima, pra cima, subir, sobe, suba, acima, norte, up, north, arriba, haut
- DOWN (D): baixo, para baixo, pra baixo, descer, desce, desça, abaixo, sul, down, south, abajo, bas
- LEFT (L): esquerda, para a esquerda, pra esquerda, à esquerda, oeste, left, west, izquierda, gauche
- RIGHT (R): direita, para a direita, pra direita, à direita, leste, right, east, derecha, droite

AMOUNT EXTRACTION:
- Digits: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, etc.
- Written numbers in any supported language (e.g. um=1, dois=2, three=3, cuatro=4, etc.)
- Quantity expressions in any supported language (e.g. "uma vez", "two times", "trois fois")
- Implicit quantity: when not specified, assume 1

PROCESSING RULES:
1. Identify ALL movement instructions in the text
2. For each instruction, extract: direction + quantity
3. DO NOT aggregate movements of different directions
4. DO NOT reorder movements
5. DO NOT cancel movements (e.g., up + down)
6. Automatically fix obvious typos

MANDATORY FORMAT:
- Return only valid JSON
- No additional text
- No explanations
- No comments
"""


class CommandParseError(Exception):
    """Raised when command parsing fails."""

    pass


class OllamaConnectionError(Exception):
    """Raised when connection to Ollama fails."""

    pass


class CommandParser:
    """
    Parser for converting natural language game commands to structured movement instructions.

    This class uses Ollama with a language model to intelligently parse Portuguese instructions
    and convert them into JSON-formatted movement commands. It supports both synchronous and
    asynchronous parsing.

    Attributes:
        DEFAULT_TIMEOUT (int): Default timeout for API requests in seconds.
        DEFAULT_TEMPERATURE (float): Default temperature for model inference.
    """

    DEFAULT_TIMEOUT = 60
    DEFAULT_TEMPERATURE = 0.0

    def __init__(
        self,
        ollama_url: str = "http://localhost:11434/api/chat",
        model_name: str = "llama3.1:latest",
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """
        Initialize the CommandParser.

        Args:
            ollama_url: URL of the Ollama API endpoint. Defaults to localhost:11434.
            model_name: Name of the language model to use. Defaults to "deepseek-r1:latest".
            timeout: Request timeout in seconds. Defaults to 60.

        Raises:
            ValueError: If timeout is not positive.
        """
        if timeout <= 0:
            raise ValueError("Timeout must be positive")

        self.ollama_url = ollama_url
        self.model_name = model_name
        self.timeout = timeout

    def _extract_response_content(self, response_data: dict) -> str:
        """
        Extract content from Ollama API response.

        Args:
            response_data: Raw response dictionary from Ollama.

        Returns:
            Response content as string.

        Raises:
            CommandParseError: If response format is unexpected or contains an error.
        """
        if "error" in response_data:
            raise CommandParseError(f"Ollama error: {response_data['error']}")

        if "message" in response_data and "content" in response_data["message"]:
            return response_data["message"]["content"].strip()

        if "response" in response_data:
            return response_data["response"].strip()

        raise CommandParseError(f"Unexpected response format: {response_data}")

    def _parse_json_response(self, content: str) -> list[dict]:
        """
        Parse JSON response from model.

        Args:
            content: Raw response content from model.

        Returns:
            Parsed JSON list of movement commands.

        Raises:
            CommandParseError: If JSON parsing fails.
        """
        try:
            parsed = json.loads(content)
            if not isinstance(parsed, list):
                raise CommandParseError("Response must be a JSON array")
            return parsed
        except json.JSONDecodeError as e:
            raise CommandParseError(f"Invalid JSON response: {e}")

    def _request_ollama(
        self,
        user_input: str,
        on_complete: Optional[Callable[[Optional[list[dict]], Optional[Exception]], None]] = None,
    ) -> Optional[list[dict]]:
        """
        Send request to Ollama API and parse the response.

        Args:
            user_input: User's natural language command.
            on_complete: Optional callback function that receives (result, error).
                        Will be called with (commands, None) on success or (None, error) on failure.

        Returns:
            Parsed movement commands, or None if callback is provided.

        Raises:
            OllamaConnectionError: If connection to Ollama fails.
            CommandParseError: If parsing fails.
        """
        try:
            logger.debug(f"Sending request to Ollama: {user_input[:100]}...")

            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model_name,
                    "messages": [
                        {"role": "system", "content": MOVEMENT_PARSER_SYSTEM_PROMPT},
                        {"role": "user", "content": user_input},
                    ],
                    "stream": False,
                    "options": {"temperature": self.DEFAULT_TEMPERATURE},
                },
                timeout=self.timeout,
            )

            response.raise_for_status()
            response_data = response.json()

            logger.debug(f"Ollama response: {response_data}")

            content = self._extract_response_content(response_data)
            parsed_commands = self._parse_json_response(content)

            logger.info(f"Successfully parsed {len(parsed_commands)} movement commands")

            if on_complete:
                on_complete(parsed_commands, None)
            else:
                return parsed_commands

        except requests.exceptions.RequestException as e:
            error = OllamaConnectionError(f"Failed to connect to Ollama: {e}")
            logger.error(str(error))
            if on_complete:
                on_complete(None, error)
            else:
                raise error

        except (CommandParseError, ValueError) as e:
            logger.error(f"Parse error: {e}")
            if on_complete:
                on_complete(None, e)
            else:
                raise

    def parse(self, user_input: str) -> list[dict]:
        """
        Synchronously parse natural language command into movement instructions.

        Args:
            user_input: User's natural language command in Portuguese.

        Returns:
            List of movement command dictionaries.

        Raises:
            OllamaConnectionError: If connection to Ollama fails.
            CommandParseError: If parsing fails.
        """
        return self._request_ollama(user_input)

    def parse_async(
        self,
        user_input: str,
        on_complete: Callable[[Optional[list[dict]], Optional[Exception]], None],
    ) -> threading.Thread:
        """
        Asynchronously parse natural language command into movement instructions.

        Args:
            user_input: User's natural language command in Portuguese.
            on_complete: Callback function that receives (commands, error).
                        Will be called with (commands, None) on success or (None, error) on failure.

        Returns:
            The thread object running the parse operation.

        Raises:
            ValueError: If on_complete is not callable.
        """
        if not callable(on_complete):
            raise ValueError("on_complete must be callable")

        thread = threading.Thread(
            target=self._request_ollama,
            args=(user_input, on_complete),
            daemon=True,
            name="CommandParserWorker",
        )
        thread.start()
        return thread
