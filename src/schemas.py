from pydantic import BaseModel, Field
from typing import List

# LLM's full response model including genres and elements.
class GameTopicResponse(BaseModel):
    genres : List[str] = Field(description="Selected game genres.")
    elements : List[str] = Field(description="Generated elements matching the genres.")

# LLM's response mode including elements only.
class ElementsResponse(BaseModel):
    elements : List[str] = Field(description="Generated elements matching the genres.")