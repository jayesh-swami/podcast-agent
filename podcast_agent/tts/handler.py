"""Stage 2 of 3, script to mp3. Takes an episode id from podcast.tts, voices the script
chunk by chunk, stores the mp3 and marks the episode ready."""

import logging

from podcast_agent.common.db.repositories import WorkerEpisodeRepository
from podcast_agent.common.storage import AudioStorage
from podcast_agent.tts.chunks import split_script
from podcast_agent.tts.synthesizer import Synthesizer

logger = logging.getLogger("tts")


class TtsHandler:
    def __init__(
        self, episodes: WorkerEpisodeRepository, synthesizer: Synthesizer, storage: AudioStorage
    ) -> None:
        self._episodes = episodes
        self._synthesizer = synthesizer
        self._storage = storage

    def handle(self, episode_id: int) -> None:
        """Load the script -> split into chunks -> voice each -> store the mp3 -> ready.

        A failure is saved on the episode and raised; the scheduler retries it later.
        """
        script = self._episodes.script_to_voice(episode_id)
        if script is None:
            return  # deleted, failed, not researched yet, or a redelivery of one done
        key = f"episodes/{episode_id}.mp3"
        try:
            chunks = split_script(script)
            audio = b""
            for number, chunk in enumerate(chunks, 1):
                self._episodes.add_step(episode_id, f"Recording part {number} of {len(chunks)}")
                audio += self._synthesizer.synthesize(chunk)
            self._storage.put_mp3(key, audio)  # same key on a retry: overwritten, not duplicated
        except Exception as exc:
            self._episodes.save_error(episode_id, f"TTS: {exc}")
            raise
        self._episodes.save_audio(episode_id, key)
        logger.info("episode %d: %d chunks, %d bytes of mp3", episode_id, len(chunks), len(audio))
