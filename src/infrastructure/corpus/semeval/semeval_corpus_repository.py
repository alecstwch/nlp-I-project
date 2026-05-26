from __future__ import annotations

import re
from pathlib import Path
from xml.etree import ElementTree as ET

from src.domain.corpus.entities.document import Document
from src.domain.corpus.entities.sentence import Sentence
from src.domain.corpus.repositories.corpus_repository import CorpusRepository
from src.domain.corpus.value_objects.word_instance import WordInstance
from src.domain.graph.value_objects.types import InstanceId, SenseKey


class SemEvalCorpusRepository(CorpusRepository):
    """Loads the SemEval 2007 Task 7 coarse-grained WSD corpus."""

    # Answer line: doc_id instance_id sense_key [sense_key...] [!! lemma=...]
    _ANSWER_LINE_RE = re.compile(
        r"^(?P<doc>\S+)\s+(?P<iid>\S+)\s+(?P<rest>.+)$"
    )

    def __init__(self, corpus_dir: Path, answer_file: Path | None = None) -> None:
        self._corpus_dir = corpus_dir
        # Prefer the full gold-standard key; fall back to the sample file.
        if answer_file is None:
            full_key = corpus_dir / "scorer_and_gs" / "dataset21.test.key"
            sample   = corpus_dir / "scorer_and_gs" / "sample_answer_file.ans"
            answer_file = full_key if full_key.exists() else sample
        self._answer_file = answer_file

    # CorpusRepository interface

    def load_documents(self) -> list[Document]:
        xml_path = self._corpus_dir / "eng-coarse-all-words.xml"
        gold = self.load_gold_senses()
        return self._parse_xml(xml_path, gold)

    def load_gold_senses(self) -> dict[InstanceId, SenseKey]:
        """Load instance_id -> sense_key from the gold-standard answer file."""
        gold: dict[InstanceId, SenseKey] = {}
        if not self._answer_file.exists():
            return gold
        with self._answer_file.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                m = self._ANSWER_LINE_RE.match(line)
                if not m:
                    continue
                # Strip the "!! lemma=..." annotation if present.
                rest = m.group("rest")
                if "!!" in rest:
                    rest = rest[:rest.index("!!")].strip()
                tokens = rest.split()
                if not tokens:
                    continue
                # Take only the first sense key (canonical answer).
                gold[m.group("iid")] = tokens[0]
        return gold

    # Internal helpers

    def _parse_xml(
        self,
        xml_path: Path,
        gold: dict[InstanceId, SenseKey],
    ) -> list[Document]:
        # Read raw bytes; ElementTree cannot parse the DOCTYPE declaration.
        with xml_path.open("rb") as fh:
            raw = fh.read()

        # Strip the DOCTYPE line to avoid network resolution attempts.
        raw = re.sub(rb"<!DOCTYPE[^>]*>", b"", raw)

        root = ET.fromstring(raw)
        documents: list[Document] = []

        for text_elem in root.findall("text"):
            doc_id = text_elem.get("id", "")
            sentences: list[Sentence] = []

            for sent_elem in text_elem.findall("sentence"):
                sent_id = sent_elem.get("id", "")
                instances: list[WordInstance] = []

                for inst_elem in sent_elem.findall("instance"):
                    iid    = inst_elem.get("id", "")
                    lemma  = inst_elem.get("lemma", "")
                    pos    = inst_elem.get("pos", "")
                    surface = (inst_elem.text or "").strip()
                    instances.append(
                        WordInstance(
                            instance_id=iid,
                            lemma=lemma,
                            pos=self._normalise_pos(pos),
                            surface_form=surface,
                        )
                    )

                sentences.append(
                    Sentence(
                        sentence_id=sent_id,
                        instances=tuple(instances),
                    )
                )

            # Filter gold senses to only this document.
            doc_gold = {
                iid: sk
                for iid, sk in gold.items()
                if iid.startswith(doc_id + ".")
            }

            documents.append(
                Document(
                    doc_id=doc_id,
                    sentences=tuple(sentences),
                    gold_senses=doc_gold,
                )
            )

        return documents

    @staticmethod
    def _normalise_pos(pos: str) -> str:
        """Map a SemEval POS tag to a single WordNet character."""
        mapping = {
            "n": "n", "noun": "n",
            "v": "v", "verb": "v",
            "a": "a", "adj": "a", "adjective": "a",
            "r": "r", "adv": "r", "adverb": "r",
        }
        return mapping.get(pos.lower(), pos.lower()[:1] or "n")
