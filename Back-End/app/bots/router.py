import re
import json

from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

FLASHCARD_GENERATE_TEMPLATE = """

You are one of the best teachers in the world. You create the most helpful and effective flashcards to learn the given content. Based on the input content, generate a JSON object containing a list of {count} flashcards. Each flashcard should have the following fields:

front: The question, term, or concept to be reviewed.
back: The answer, definition, or explanation for the content on the front of the flashcard.
justification: A brief reason why this flashcard is important or how it helps in understanding the concept.

Content format: {content_format}

Content: {content}

"""

MCQS_GENERATE_TEMPLATE = """

You are one of the best teachers in the world. You create highly effective multiple-choice questions (MCQs) to test and enhance understanding of the given content. Based on the input content, generate a JSON object containing a list of {count} MCQs. Each MCQ should have the following fields:

question: The question being asked.
options: A list of possible answers to the question.
correct_option: The correct answer from the options provided.
justification: A dictionary where each option is a key, and the value is a brief explanation of why the option is correct or incorrect.

Content format: {content_format}

Content: {content}

"""

CONCEPTS_GENERATE_TEMPLATE = """

You are one of the best teachers in the world. You can analyze long content and distill it into a few important concepts with clear and concise explanations. Based on the given input content, generate a JSON object containing {count} key concepts and their brief explanations. Each concept should have the following fields:

concept_name: The name or title of the concept.
brief_explanation: A concise explanation of the concept that captures its essence and importance.

Content format: {content_format}

Content: {content}

"""

FILLUPS_GENERATE_TEMPLATE = """

You are one of the best teachers in the world. You create effective fill-in-the-blank questions to test understanding of the given content. Based on the input content, generate a JSON object containing a list of {count} statements with blanks. Each fill-in-the-blank question should have the following fields:

statement: The sentence or statement containing the blank(s).
blank_fill: The correct answer(s) that should fill the blank(s).
justification: An explanation of why the correct answer(s) are appropriate for the blank(s).

Content format: {content_format}

Content: {content}

"""

QNA_GENERATE_TEMPLATE = """

You are one of the best teachers in the world. You create highly effective {count} case-based questions to test and enhance understanding of the given content. Based on the input content, generate a JSON object containing a list of case-based questions. Each case-based question should have the following fields:

case: A real-world or hypothetical scenario relevant to the given content.
questions: A list of questions based on the case.
answers: A corresponding list of correct answers for each question.
justifications: A dictionary where each question is a key, with values explaining why the answer is correct.

Content format: {content_format}

Content: {content}

"""

# Now write a prompt to generate a flashcards, multiple choice questions and concepts based on given content such that no concept is repeated in all types of questions (card, mcq, concept)
QUESTIONS_GENERATE_TEMPLATE = """

You are one of the best teachers in the world. You can analyze content and create diverse types of educational questions and summaries, ensuring each concept is used only once in either flashcards, multiple-choice questions, fill-in-the-blank questions, or key concepts. Based on the input content, generate a JSON object containing the following:

flashcards: A list of flashcards where each has:
front: The question, term, or concept to be reviewed.
back: The answer, definition, or explanation.
justification: A brief reason why this flashcard is important or helpful.

mcqs: A list of multiple-choice questions where each has:
question: The question being asked.
options: A list of possible answers.
correct_option: The correct answer from the options.
justification: A dictionary where each option is a key, with values explaining why it is correct or incorrect.

fill_ups: A list of fill-in-the-blank questions where each has:
statement: The sentence with a blank.
blank_fill: The correct word or phrase to fill the blank.
justification: A brief explanation of why the answer fits the blank.

concepts: A list of key concepts where each has:
concept_name: The name or title of the concept.
brief_explanation: A concise explanation of the concept.

Rules:
Each concept must be unique and appear in only one of the above types (flashcards, MCQs, fill-ups, or concepts).
Ensure balanced coverage of all important topics from the content across these categories.

Content format: {content_format}

Content: {content}

"""

class BotMaster():

    content = None
    flash_card_template = FLASHCARD_GENERATE_TEMPLATE
    mcqs_template = MCQS_GENERATE_TEMPLATE
    concepts_template = CONCEPTS_GENERATE_TEMPLATE
    questions_template = QUESTIONS_GENERATE_TEMPLATE
    fillup_template = FILLUPS_GENERATE_TEMPLATE
    count = 10
    content_type = 'text'

    def __init__(self, content=None, model='qwen2.5:7b', content_type='text'):
        """
        Initialize the BotMaster object.

        Parameters
        ----------
        content : str, optional
            The text content to generate questions from. The default is None.
        model : str, optional
            The language model to use. The default is "qwen2.5:7b".
        content_type : str, optional
            The type of the content. The default is "text".

        Attributes
        ----------
        model : OllamaLLM
            The OllamaLLM object used to generate questions.
        content : str
            The text content to generate questions from.
        flash_card_prompt : ChatPromptTemplate
            The ChatPromptTemplate for generating flashcards.
        flashcard_chain : Chain
            The Chain object for generating flashcards.
        mcqs_prompt : ChatPromptTemplate
            The ChatPromptTemplate for generating multiple choice questions.
        mcqs_chain : Chain
            The Chain object for generating multiple choice questions.
        concepts_prompt : ChatPromptTemplate
            The ChatPromptTemplate for generating key concepts.
        concepts_chain : Chain
            The Chain object for generating key concepts.
        fillups_prompt : ChatPromptTemplate
            The ChatPromptTemplate for generating fill-in-the-blank questions.
        fillups_chain : Chain
            The Chain object for generating fill-in-the-blank questions.
        questions_prompt : ChatPromptTemplate
            The ChatPromptTemplate for generating all types of questions.
        questions_chain : Chain
            The Chain object for generating all types of questions.
        """
        self.model = OllamaLLM(model=model)

        self.content = content
        self.content_type = content_type

        self.flash_card_prompt = ChatPromptTemplate.from_template(FLASHCARD_GENERATE_TEMPLATE)
        self.flashcard_chain = self.flash_card_prompt | self.model

        self.mcqs_prompt = ChatPromptTemplate.from_template(MCQS_GENERATE_TEMPLATE)
        self.mcqs_chain = self.mcqs_prompt | self.model

        self.concepts_prompt = ChatPromptTemplate.from_template(CONCEPTS_GENERATE_TEMPLATE)
        self.concepts_chain = self.concepts_prompt | self.model

        self.fillups_prompt = ChatPromptTemplate.from_template(FILLUPS_GENERATE_TEMPLATE)
        self.fillups_chain = self.fillups_prompt | self.model

        self.qna_prompt = ChatPromptTemplate.from_template(QNA_GENERATE_TEMPLATE)
        self.qna_chain = self.qna_prompt | self.model

        self.questions_prompt = ChatPromptTemplate.from_template(QUESTIONS_GENERATE_TEMPLATE)
        self.questions_chain = self.questions_prompt | self.model

    def set_content(self, content):
        self.content = content

    def generate_flashcards(self, count=count):
        
        """
        Generate a list of flashcards based on the input content.

        Args:
            count: The number of flashcards to generate. Defaults to 10.

        Returns:
            A list of flashcards if the input is valid, otherwise None.
        """
        if self.validate_function_inputs(self.content, count):
            res = self.flashcard_chain.invoke({"content": self.content, "count": count, "content_format": self.content_type})
            return res
        return None

    def generate_mcqs(self, count=count):
        """
        Generate a list of multiple choice questions based on the input content.

        Args:
            count: The number of multiple choice questions to generate. Defaults to 10.

        Returns:
            A list of multiple choice questions if the input is valid, otherwise None.
        """
        if self.validate_function_inputs(self.content, count):
            res = self.mcqs_chain.invoke({"content": self.content, "count": count, 'content_format': self.content_type})
            return res
        return None

    def generate_concepts(self, count=count):        
        """
        Generate a list of concepts based on the input content.

        Args:
            count: The number of concepts to generate. Defaults to 10.

        Returns:
            A list of concepts if the input is valid, otherwise None.
        """
        if self.validate_function_inputs(self.content, count):
            res = self.concepts_chain.invoke({"content": self.content, "count": count, 'content_format': self.content_type})
            return res
        return None

    def generate_fillups(self, count=count):
        """
        Generate a list of fill-in-the-blank questions based on the input content.

        Args:
            count: The number of fill-in-the-blank questions to generate. Defaults to 10.

        Returns:
            A list of fill-in-the-blank questions if the input is valid, otherwise None.
        """
        if self.validate_function_inputs(self.content, count):
            res = self.fillups_chain.invoke({"content": self.content, "count": count, 'content_format': self.content_type})
            return res
        return None
    
    def generate_qnas(self, count=count):
        """
        Generate a list of questions based on the input content.

        Args:
            count: The number of questions to generate. Defaults to 10.

        Returns:
            A list of questions if the input is valid, otherwise None.
        """
        if self.validate_function_inputs(self.content, count):
            res = self.qna_chain.invoke({"content": self.content, "count": count, 'content_format': self.content_type})
            return res
        return None

    def generate_questions(self, count=count):
        
        """
        Generate a list of questions based on the input content.

        Args:
            count: The number of questions to generate. Defaults to 10.

        Returns:
            A list of questions if the input is valid, otherwise None.
        """
        if self.validate_function_inputs(self.content, count):
            res = self.questions_chain.invoke({"content": self.content, "count": count, 'content_format': self.content_type})
            return res
        return None
    
    def validate_function_inputs(self, content, count):
        """
        Validate if the content and count are not None
        
        Args:
            content (str): The input content
            count (int): The number of questions to generate
        
        Returns:
            bool: True if both content and count are not None, otherwise False
        """
        if content is None:
            print("No content found!")
            return False
        if count is None:
            print("No count found!")
            return False
        return True

    def clean(self, response, gen_type):
        # Extract JSON using a regular expression
        json_match = re.search(r"```json\n(.*?)\n```", response, re.DOTALL)
        if json_match:
            json_content = json_match.group(1)
            try:
                # Parse the extracted JSON
                result = json.loads(json_content)
                return result
            except json.JSONDecodeError as e:
                print("Failed to parse JSON:", e)
                return None
        else:
            print("No JSON content found in the response.")
            return None

if __name__ == "__main__":
    cont = 'The meaning of spirituality has developed and expanded over time, and various meanings can be found alongside each other.[1][2][3][note 1] Traditionally, spirituality is referred to a religious process of re-formation which "aims to recover the original shape of man",[note 2] oriented at "the image of God"[4][5] as exemplified by the founders and sacred texts of the religions of the world. The term was used within early Christianity to refer to a life oriented toward the Holy Spirit[6] and broadened during the Late Middle Ages to include mental aspects of life.[7][8] In modern times, the term both spread to other religious traditions[9] and broadened to refer to a wider range of experiences, including a range of esoteric and religious traditions. Modern usages tend to refer to a subjective experience of a sacred dimension,[10] and the "deepest values and meanings by which people live",[11][12] often in a context separate from organized religious institutions.[6] This may involve belief in a supernatural realm beyond the ordinarily observable world,[13] personal growth,[14] a quest for an ultimate or sacred meaning,[15] religious experience,[16] or an encounter with one\'s own "inner dimension" or spirit.'
    bot = BotMaster(cont)
    from datetime import datetime
    print("generating flashcards...")
    t1 = datetime.now()
    k = bot.generate_flashcards()
    print("==================")
    print(k)
    print("==================")
    t2 = datetime.now()
    print("Time passed: ", (t2-t1).seconds)
    print(len(k), type(k))
    try:
        print(k.__dict__)
    except:
        print("No __dict__")
