from langchain_core.language_models import GenericFakeChatModel


class ScriptedModel(GenericFakeChatModel):
    """A fake LLM for agents. Its replies are given in advance, one per turn."""

    def bind_tools(self, tools, **kwargs):
        return self  # a real model is told about the tools here
