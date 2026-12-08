import json
import time
from typing import Any
from app.config.settings import settings

from ollama import Client


class AIService:

    def __init__(self):
        self.model = settings.ollama_model
        self.client = Client(host=settings.ollama_host)

    def analyze_resume(
        self,
        content: str | list[bytes] | list[dict],
        content_type: str
    ) -> dict[str, Any]:

        prompt = self._build_prompt()

        if content_type == "text":

            message = {
                "role": "user",
                "content": prompt + "\n\nCV:\n" + content
            }

        elif content_type == "images":

            images = []

            for image in content:

                if isinstance(image, dict):
                    image_data = image.get("image")

                    if image_data:
                        images.append(image_data)

                else:
                    images.append(image)

            message = {
                "role": "user",
                "content": prompt,
                "images": images
            }

        elif content_type == "hybrid":

            text_parts = []
            images = []

            for page in content:

                # Página solamente con texto
                if page["type"] == "text":

                    text_parts.append(
                        f"\n--- Página {page['page']} ---\n"
                        f"{page['content']}"
                    )

                # Página solamente con imagen
                elif page["type"] == "image":

                    images.append(page["content"])

                # Página con texto + imagen
                elif page["type"] == "hybrid":

                    page_text = page["content"].get("text", "")
                    page_image = page["content"].get("image")

                    if page_text:
                        text_parts.append(
                            f"\n--- Página {page['page']} ---\n"
                            f"{page_text}"
                        )

                    if page_image:
                        images.append(page_image)

            hybrid_content = prompt

            if text_parts:
                hybrid_content += (
                    "\n\nTEXTO EXTRAÍDO DEL CV:\n"
                    + "\n".join(text_parts)
                )

            if images:
                hybrid_content += (
                    "\n\nTambién se incluyen imágenes de las páginas "
                    "que contienen información visual. "
                    "Analiza el texto visible dentro de estas imágenes "
                    "y combínalo con el texto extraído del PDF."
                )

            message = {
                "role": "user",
                "content": hybrid_content,
                "images": images
            }

        else:
            raise ValueError(
                f"Unsupported content type: {content_type}"
            )

        if "images" in message:
            print("\n=== IMAGE DEBUG ===")
            print("Number of images:", len(message["images"]))
            print(
                "Image types:",
                [type(image).__name__ for image in message["images"]]
            )
            print("===================\n")

        start = time.perf_counter()

        response = self.client.chat(
            model=self.model,
            messages=[message],
            format="json",
            options={
                "num_predict": 3000,
                "temperature": 0,
                "num_ctx": 8192,
            },
        )

        ollama_time = time.perf_counter() - start

        prompt_token_count = response.prompt_eval_count or 0
        output_token_count = response.eval_count or 0
        prompt_eval_duration = response.prompt_eval_duration or 0
        eval_duration = response.eval_duration or 0

        print("\n=== OLLAMA METRICS ===")

        print(f"Total Ollama:       {ollama_time:.3f}s")
        print(f"Prompt tokens:      {prompt_token_count}")
        print(f"Output tokens:      {output_token_count}")
        print(
            f"Total tokens:       "
            f"{prompt_token_count + output_token_count}"
        )

        print(
            f"Prompt eval time:   "
            f"{prompt_eval_duration / 1_000_000_000:.3f}s"
        )

        print(
            f"Generation time:    "
            f"{eval_duration / 1_000_000_000:.3f}s"
        )

        print("======================\n")

        if not response.message.content:
            raise RuntimeError(
                "Ollama returned no final content."
            )

        try:
            data = json.loads(response.message.content)

        except json.JSONDecodeError as e:
            raise RuntimeError(
                f"Invalid JSON returned by Ollama: {e}"
            )

        if not isinstance(data, dict):
            raise RuntimeError(
                "Ollama returned JSON that is not an object."
            )

        return data

    def _build_prompt(self) -> str:
        return """
Analiza el CV proporcionado y extrae únicamente la información visible.

Devuelve ÚNICAMENTE un JSON válido con esta estructura:

{
    "name": null,
    "email": null,
    "phone": null,
    "location": null,
    "summary": null,
    "skills": [],
    "experience": [],
    "education": [],
    "certifications": [],
    "projects": []
}

Reglas:

- Extrae únicamente información visible en el CV.
- No inventes información.
- Si un campo individual no aparece, utiliza null.
- Si una lista no contiene información, utiliza [].
- Analiza toda la información disponible.
- Mantén el contenido original cuando sea posible.
- No agregues explicaciones.
- No utilices Markdown.
- La respuesta debe ser únicamente JSON válido.
- Identifica proyectos personales, académicos o profesionales mencionados en el CV.
- No confundas proyectos con experiencia laboral.
"""