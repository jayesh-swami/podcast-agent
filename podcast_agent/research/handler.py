"""Stage 1 of 3, topic to script. Takes an episode id from podcast.research, searches
the news, writes the script, saves it and passes the episode on to podcast.tts."""

import logging
from functools import partial

from podcast_agent.common import mq
from podcast_agent.common.db.repositories import WorkerEpisodeRepository
from podcast_agent.research.script_writer import ScriptWriter
from podcast_agent.research.searcher import Searcher, count_articles

logger = logging.getLogger("research")


class ResearchHandler:
    def __init__(
        self, episodes: WorkerEpisodeRepository, searcher: Searcher, writer: ScriptWriter
    ) -> None:
        self._episodes = episodes
        self._searcher = searcher
        self._writer = writer

    def handle(self, episode_id: int) -> str | None:
        """Load -> skip if done -> search -> write -> save the script -> on to TTS.

        A failure is saved on the episode and raised; the scheduler retries it later.
        """
        task = self._episodes.research_task(episode_id)
        if task is None:
            return None  # deleted with its briefing, failed, or already ready
        if task.script is None:  # else a redelivery after a lost publish: pass it on
            report = partial(self._episodes.add_step, episode_id)
            try:
                report("Deciding what to search for")
                sources = self._searcher.search(task.topic, task.category, report)
                report(f"Writing a script from {count_articles(sources)}")
                script = self._writer.write(task.topic, sources)
            except Exception as exc:
                self._episodes.save_error(episode_id, f"Research: {exc}")
                raise
            self._episodes.save_script(episode_id, script, [s.citation() for s in sources])
            logger.info("episode %d: script of %d characters", episode_id, len(script))
        return mq.TTS
