import json
import hashlib
import math
import re

from pathlib import Path
from collections import Counter
from decimal import Decimal
from functools import lru_cache


class CloudKnowledgeBase:

    VERSION = "8.0"

    EXPECTED_SHA256 = (
        "2f4899cd096ce7f0aa29497497f79a77b"
        "4c9c39f7d81651eaad9f2ace7a86131"
    )

    STOPWORDS = set(
        "a an the is are was were be been being "
        "of to in for on at by and or as it this "
        "that with from what which how can could "
        "would should do does did our their about "
        "me tell you we".split()
    )

    def __init__(self, path):

        raw = Path(path).read_bytes()

        digest = hashlib.sha256(raw).hexdigest()

        if digest != self.EXPECTED_SHA256:

            raise ValueError(
                "Cloud knowledge integrity check failed"
            )

        self.data = json.loads(raw)

        if (
            self.data.get("raw_reviews_included") is not False
            or self.data.get("customer_identities_included")
            is not False
            or self.data.get("public_hosting_user_authorized")
            is not True
        ):

            raise PermissionError(
                "Cloud evidence authorization invalid"
            )

        self.documents = {

            doc["document_id"]: doc

            for doc in self.data["documents"]
        }

        self.facts = {

            fact["fact_id"]: fact

            for fact in self.data["numerical_facts"]
        }

        if len(self.documents) != 20 or len(self.facts) != 9:

            raise ValueError(
                "Unexpected knowledge base scope"
            )

        for fact in self.facts.values():

            if fact.get("locally_verified") is not True:

                raise ValueError(
                    "Unverified numerical fact"
                )

        self.tokens = {}

        for did, doc in self.documents.items():

            content = (

                doc["title"] + " "

                + json.dumps(
                    doc["content"],
                    ensure_ascii=False,
                    sort_keys=True
                )
            )

            self.tokens[did] = Counter(
                self.tokenize(content)
            )

        self.document_frequency = Counter()

        for words in self.tokens.values():

            self.document_frequency.update(words.keys())

        self.average_length = (

            sum(
                sum(words.values())
                for words in self.tokens.values()
            )

            / len(self.tokens)
        )

    @classmethod
    def tokenize(cls, text):

        words = re.findall(
            r"[a-z0-9]+",
            text.casefold()
        )

        return [

            word for word in words

            if word not in cls.STOPWORDS
        ]

    def search(self, question, top_k=5, categories=None):

        if not isinstance(question, str):

            raise TypeError("Question must be text")

        if not 1 <= top_k <= 20:

            raise ValueError("Invalid retrieval limit")

        terms = set(
            self.tokenize(question)
        )

        results = []

        for did, counts in self.tokens.items():

            doc = self.documents[did]

            if categories and doc["category"] not in categories:

                continue

            length = sum(counts.values())

            score = 0.0

            for term in terms:

                frequency = counts.get(term, 0)

                if not frequency:
                    continue

                df = self.document_frequency[term]

                idf = math.log(

                    1 + (

                        len(self.documents) - df + 0.5

                    ) / (df + 0.5)
                )

                denominator = frequency + 1.5 * (

                    0.25 + 0.75 * length
                    / self.average_length
                )

                score += (

                    idf * frequency * 2.5
                    / denominator
                )

            if score > 0:

                results.append({

                    "document_id": did,

                    "score": round(score, 6),

                    "document": doc
                })

        return sorted(

            results,

            key=lambda row: (
                -row["score"],
                row["document_id"]
            )

        )[:top_k]

    def get_document(self, document_id):

        return self.documents.get(document_id)

    def verify_fact(self, fact_id):

        canonical = self.data.get(
            "fact_aliases", {}
        ).get(fact_id, fact_id)

        fact = self.facts.get(canonical)

        if not fact:

            return None

        if fact.get("locally_verified") is not True:

            return None

        if fact.get("unit") == "percent":

            numerator = Decimal(
                str(fact["numerator"])
            )

            denominator = Decimal(
                str(fact["denominator"])
            )

            if denominator <= 0:

                return None

            calculated = (

                numerator / denominator * 100

            ).quantize(Decimal("0.0001"))

            if calculated != Decimal(
                str(fact["value"])
            ):

                return None

        return dict(fact)


@lru_cache(maxsize=1)
def load_candidate_knowledge_base():

    path = (

        Path.home() / ".n8n-files"

        / "UC_Discovery_AI_Cloud_Knowledge_Base_V8_Candidate.json"
    )

    return CloudKnowledgeBase(path)
