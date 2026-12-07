
import re
import time

from langgraph.graph import StateGraph, START, MessagesState
from langchain_core.messages import AIMessage, SystemMessage

from src.chatbot.llm import get_llm
from src.chatbot.prompts import get_chat_prompt
from src.chatbot.memory import get_memory
from src.chatbot.code_validator import validate_python_code
from src.chatbot.knowledge.retriever import retrieve_knowledge


MIN_RELEVANCE_SCORE = 3


def normalize_text(value):
    return re.sub(r"\s+", " ", value).strip(" .!?").lower()


def get_favourite_answer(messages):

    if not messages:
        return None

    question = str(messages[-1].content)

    question_match = re.search(
        r"\bwhat\s+is\s+my\s+favo(?:u)?rite\s+(.+?)\s*\??$",
        question,
        re.IGNORECASE
    )

    if not question_match:
        return None

    category = normalize_text(question_match.group(1))

    for message in reversed(messages[:-1]):

        if message.type != "human":
            continue

        fact = str(message.content)

        fact_match = re.search(
            r"\bmy\s+favo(?:u)?rite\s+(.+?)\s+is\s+(.+?)(?:[.!?]\s*)?$",
            fact,
            re.IGNORECASE
        )

        if fact_match:

            saved_category = normalize_text(fact_match.group(1))
            saved_value = fact_match.group(2).strip(" .!?")

            if saved_category == category:
                return (
                    f"Your favourite {category} is {saved_value}."
                )

    return (
        f"You haven't told me your favourite {category} yet."
    )

def get_personal_fact_acknowledgement(question):
    match = re.search(
        r"\bmy\s+favo(?:u)?rite\s+(.+?)\s+is\s+(.+?)(?:[.!?]\s*)?$",
        question,
        re.IGNORECASE
    )

    if not match:
        return None

    category = match.group(1).strip()
    value = match.group(2).strip(" .!?")

    return (
        f"Got it. Your favourite {category} is {value}."
    )

def format_knowledge(knowledge, include_code=True):

    context_parts = [
        "VERIFIED KNOWLEDGE BASE INFORMATION",
        f"Topic: {knowledge['topic']}",
        "",
        "Core Information:",
        knowledge["content"],
        "",
        "Concepts and Explanations:"
    ]

    for index, step in enumerate(
        knowledge.get("steps", []),
        start=1
    ):
        context_parts.extend([
            f"{index}. {step['name']}",
            step["explanation"],
            ""
        ])

    example = knowledge.get("example")

    if example:

        context_parts.extend([
            "PRACTICAL EXAMPLE",
            f"Scenario: {example['scenario']}",
            "",
            "Implementation Steps:"
        ])

        for index, process in enumerate(
            example.get("process", []),
            start=1
        ):
            context_parts.append(f"{index}. {process}")

        code = example.get("code")

        if code and include_code:            context_parts.extend([
                "",
                "VERIFIED PYTHON CODE:",
                code
            ])

        output = example.get("output")

        if output:
            context_parts.extend([
                "",
                "VERIFIED CODE OUTPUT:",
                output
            ])

        context_parts.extend([
            "",
            "Expected Result:",
            example.get("result", "")
        ])

    context_parts.extend([
        "",
        "ANSWER GENERATION INSTRUCTIONS:",
        "1. Generate an original, natural and conversational explanation.",
        "2. Do not copy the knowledge base as a fixed answer.",
        "3. Explain technical concepts clearly and use simple language.",
        "4. Never invent sample data or query results.",
        "5. Use only verified query results.",
        "6. If actual data is unavailable, explain that the exact result cannot be determined.",
        "7. Explain what the verified example demonstrates, but do not reproduce its code. The application will display the verified code separately.",
        "8. Preserve the meaning of the verified Python code.",
        "9. Do not invent code output. Use the verified output when showing this example.",
        "10. Organize the answer with headings and numbered steps when appropriate.",
        "11. Explain every important concept needed to understand the answer.\n"
        "12. For SQL questions, explain the role of WHERE, GROUP BY, aggregate "
        "13. functions, and HAVING whenever they are relevant.\n"
        "14. Explain the query execution logic in the correct order using numbered steps.\n"
        "15. Connect each SQL clause to the corresponding part of the verified query.\n"
        "16. Do not skip GROUP BY when explaining a query that uses grouping.\n"
        "17. Explain what each aggregate function does, including COUNT(*), "
            "when it appears in the verified query.\n"
        "18. Avoid unnecessary repetition.",
        "",
        "ACCURACY RULES:",
        "1. Treat the verified knowledge above as the source of truth.",
        "2. Do not invent libraries, functions or APIs.",
        "3. If information is missing, clearly acknowledge the limitation."
    ])

    return "\n".join(context_parts)



def create_structured_answer(knowledge):

    answer = [
        f"## {knowledge['topic']}",
        "",
        knowledge["content"],
        "",
        "## Step-by-Step Process"
    ]

    for index, step in enumerate(
        knowledge.get("steps", []),
        start=1
    ):

        answer.extend([
            f"### {index}. {step['name']}",
            step["explanation"],
            ""
        ])

    example = knowledge.get("example")

    if example:

        answer.extend([
            "## Practical Example",
            "",
            f"**Scenario:** {example['scenario']}",
            "",
            "**Process:**",
            ""
        ])

        for index, process in enumerate(
            example.get("process", []),
            start=1
        ):

            answer.append(f"{index}. {process}")

        answer.extend([
            "",
            "**Expected Result:**",
            example["result"]
        ])

    return "\n".join(answer)




def create_recipe_answer(knowledge, question):

    recipe = knowledge.get("recipe")

    if not recipe:
        return None

    question_lower = question.lower()

    # Identify exactly what the user requested.
    ingredients_only = bool(
        re.search(
            r"\b(ingredients|ingredient list|what do i need)\b",
            question_lower
        )
    )

    instructions_only = bool(
        re.search(
            r"\b(how to cook|how to prepare|cooking instructions|"
            r"preparation method|steps to cook|how is it made)\b",
            question_lower
        )
    )

    answer = [f"## {recipe['name']}", ""]

    # Ingredients-only response.
    if ingredients_only and not instructions_only:

        answer.append("## Ingredients")

        for ingredient in recipe.get("ingredients", []):
            answer.append(f"- {ingredient}")

        answer.extend([
            "",
            f"**Servings:** {recipe.get('servings', 'Not specified')}"
        ])

        return "\n".join(answer)

    # Instructions-only response.
    if instructions_only and not ingredients_only:

        answer.append("## Instructions")

        for index, step in enumerate(
            recipe.get("steps", []), start=1
        ):
            answer.append(f"{index}. {step}")

        return "\n".join(answer)

    # Complete recipe response.
    answer.extend([
        f"**Servings:** {recipe.get('servings', 'Not specified')}",
        "",
        "## Ingredients"
    ])

    for ingredient in recipe.get("ingredients", []):
        answer.append(f"- {ingredient}")

    answer.extend(["", "## Instructions"])

    for index, step in enumerate(
        recipe.get("steps", []), start=1
    ):
        answer.append(f"{index}. {step}")

    serving = recipe.get("serving")

    if serving:
        answer.extend([
            "",
            "## Serving Suggestion",
            serving
        ])

    return "\n".join(answer)


def create_chatbot():

    llm = get_llm()
    prompt = get_chat_prompt()

    def chatbot_node(state: MessagesState):

        conversation = state["messages"]
        question = str(conversation[-1].content)
        
                # Handle simple greetings without calling the LLM.
        if re.fullmatch(
            r"\s*(hi|hello|hey|good morning|good afternoon|"
            r"good evening|howdy)[!?.\s]*",
            question,
            re.IGNORECASE
        ):
            return {
                "messages": [
                    AIMessage(content="Hello! How can I help you today?")
                ]
            }
        
        # Resolve recipe follow-up questions using conversation history.
        recipe_follow_up = re.search(
            r"\b(its|that|this|same)\s+"
            r"(recipe|ingredients|preparation|instructions)\b",
            question,
            re.IGNORECASE
        )

        if recipe_follow_up:

            for previous_message in reversed(conversation[:-1]):

                if previous_message.type != "human":
                    continue

                previous_question = str(previous_message.content)

                if re.search(
                    r"\b(biryani|pasta|paneer|pizza|cake|rice|"
                    r"chicken|vegetable|veg)\b",
                    previous_question,
                    re.IGNORECASE
                ):

                    question = (
                        previous_question + " " + question
                    )

                    break

        print("\nMEMORY DEBUG:")

        for message in conversation:
            print(message.type, ":", message.content)

        # Step 1: Check personal favourite memory.
        memory_answer = get_favourite_answer(conversation)

        if memory_answer is not None:

            return {
                "messages": [
                    AIMessage(content=memory_answer)
                ]
            }
            
            
                    # Acknowledge personal facts without calling the LLM.
        personal_acknowledgement = (
            get_personal_fact_acknowledgement(question)
        )

        if personal_acknowledgement is not None:
            return {
                "messages": [
                    AIMessage(content=personal_acknowledgement)
                ]
            }
            
        # Detect when the user specifically requests a coding approach.
        requires_custom_approach = bool(
            re.search(
                r"\b(if|elif|else|for|while|recursion|recursive|"
                r"lambda|list comprehension)\b",
                question,
                re.IGNORECASE
            )
        )

        # Step 2: Retrieve relevant technical knowledge.
        knowledge = retrieve_knowledge(question)
        
        example = knowledge.get("example") if knowledge else None

        knowledge_context = None

        if knowledge and knowledge["score"] >= MIN_RELEVANCE_SCORE:

            print("\nKNOWLEDGE RETRIEVAL:")
            print("Topic:", knowledge["topic"])
            print("Score:", knowledge["score"])

            knowledge_context = format_knowledge(
                knowledge,
                include_code=not requires_custom_approach
            )
        else:

            print(
                "\nNo relevant knowledge found. "
                "Using normal LLM response."
            )
            
        # Return trusted local factual answers directly.
        # Do not let Qwen rewrite or contradict them.
        if (
            knowledge
            and knowledge["score"] >= MIN_RELEVANCE_SCORE
            and knowledge.get("answer_mode") == "direct"
        ):
            return {
                "messages": [
                    AIMessage(content=knowledge["content"])
                ]
            }
            
        # Prevent returning a chicken recipe for a vegetarian request.
        is_veg_request = re.search(
            r"\b(veg|vegetarian|vegetable)\b",
            question,
            re.IGNORECASE
        )

        recipe = knowledge.get("recipe") if knowledge else None

        if (
            is_veg_request
            and recipe
            and "chicken" in recipe.get("name", "").lower()
        ):
            return {
                "messages": [
                    AIMessage(
                        content=(
                            "I don't currently have a vegetarian biryani "
                            "recipe in my knowledge base. I only have a "
                            "chicken biryani recipe, so I won't provide "
                            "that as a vegetarian recipe."
                        )
                    )
                ]
            }
            
        # Step 3: Return verified recipes directly.
        is_recipe_request = re.search(
            r"\b(recipe|ingredients?|how to cook|how to prepare|"
            r"cooking instructions|preparation method|"
            r"steps to cook|how is it made)\b",
            question,
            re.IGNORECASE
        )
        
                # Do not generate unsupported recipes with the small local model.
        if (
            is_recipe_request
            and (
                not knowledge
                or knowledge["score"] < MIN_RELEVANCE_SCORE
                or not knowledge.get("recipe")
            )
        ):
            return {
                "messages": [
                    AIMessage(
                        content=(
                            "I don't currently have a reliable stored recipe "
                            "for this dish. I don't want to provide potentially "
                            "incorrect ingredients or cooking instructions. "
                            "This recipe can be added to my local knowledge base "
                            "after verification."
                        )
                    )
                ]
            }

        if (
            is_recipe_request
            and knowledge
            and knowledge["score"] >= MIN_RELEVANCE_SCORE
            and knowledge.get("recipe")
        ):

            print("\nVERIFIED RECIPE ANSWER USED")

            recipe_answer = create_recipe_answer(knowledge, question)
            return {
                "messages": [
                    AIMessage(content=recipe_answer)
                ]
            }

        # Step 3: Generate deterministic structured answers.
        is_step_by_step = re.search(
            r"\bstep[\s-]*by[\s-]*step\b",
            question,
            re.IGNORECASE
        )

        if (
            is_step_by_step
            and knowledge
            and knowledge["score"] >= MIN_RELEVANCE_SCORE
            and knowledge.get("steps")
        ):

            print("\nSTRUCTURED KNOWLEDGE ANSWER USED")

            structured_answer = create_structured_answer(knowledge)

            return {
                "messages": [
                    AIMessage(content=structured_answer)
                ]
            }
            
        
        # Return stored code directly for relevant code-generation requests.
        is_code_request = re.search(
            r"\b(write|generate|create|show|give|provide)\b"
            r".*\b(code|query|program|example)\b",
            question,
            re.IGNORECASE
        )

        if (
            is_code_request
            and not requires_custom_approach
            and knowledge
            and knowledge["score"] >= MIN_RELEVANCE_SCORE
        ):
            example = knowledge.get("example")

            if example and example.get("code"):
                topic = knowledge.get("topic", "").lower()

                if "sql" in topic:
                    language = "sql"
                elif "python" in topic or "oop" in topic:
                    language = "python"
                else:
                    language = ""

                answer = (
                    f"## {example['scenario']}\n\n"
                    f"```{language}\n"
                    f"{example['code']}\n"
                    "```\n\n"
                    f"**Expected Result:**\n\n"
                    f"{example.get('output', '')}\n\n"
                    f"**Explanation:** {example.get('result', '')}"
                )

                print("\nVERIFIED CODE ANSWER USED")

                return {
                    "messages": [AIMessage(content=answer)]
                }

        # Step 4: Build the conversation prompt.
        prompt_messages = prompt.invoke({
            "history": conversation[:-1],
            "question": question
        }).to_messages()

        # Step 5: Add retrieved knowledge when available.
        if knowledge_context:

            prompt_messages.insert(
                1,
                SystemMessage(content=knowledge_context)
            )

        # Step 6: Generate the natural-language answer and measure its time.
        start_time = time.perf_counter()

        response = llm.invoke(prompt_messages)

        end_time = time.perf_counter()

        print(f"\nLLM RESPONSE TIME: {end_time - start_time:.2f} seconds")        
        # Validate Python code only when the user requests code.
        if is_code_request:

            is_valid, validation_message = validate_python_code(
                str(response.content)
            )

            if not is_valid:
                print("\nCODE VALIDATION FAILED:", validation_message)

                correction_prompt = (
                    "The following Python code contains a syntax error.\n"
                    f"{validation_message}\n\n"
                    "Correct the code. Preserve the original task.\n"
                    "Return the complete corrected answer with a Python code block.\n\n"
                    f"Original answer:\n{response.content}"
                )

                corrected_response = llm.invoke(correction_prompt)

                is_valid, validation_message = validate_python_code(
                    str(corrected_response.content)
                )

                if is_valid:
                    response = corrected_response
                else:
                    response = AIMessage(
                        content=(
                            "I generated Python code, but it failed syntax validation. "
                            "I cannot provide it as a working solution.\n\n"
                            f"Validation detail: {validation_message}"
                        )
                    )

        
        # Clearly label AI-generated recipes as unverified.
        if re.search(
            r"\b(recipe|ingredients|how to cook|how to prepare|"
            r"cooking instructions|preparation method)\b",
            question,
            re.IGNORECASE
        ):

            response = AIMessage(
                content=(
                    "**AI-generated recipe (not independently verified)**\n\n"
                    "This recipe was generated by the local language model. "
                    "Please check the ingredients, quantities and cooking "
                    "instructions before preparing it.\n\n"
                    + str(response.content)
                )
            )
        
        # Remove generated examples and verification code when verified code exists.
        if knowledge and (knowledge.get("example") or {}).get("code"):
            answer_text = str(response.content)

            # Remove generated example, verification, and output sections.
            answer_text = re.split(
                r"(?im)^\s*(?:#{1,6}\s*)?"
                r"(?:practical\s+example|code\s+example|example|"
                r"verification|example\s+output|sample\s+output|query\s+output)"
                r"\s*:?\s*$",
                answer_text,
                maxsplit=1
            )[0].strip()

            # Remove any remaining generated code blocks.
            answer_text = re.sub(
                r"```[\s\S]*?```",
                "",
                answer_text
            ).strip()

            response = AIMessage(content=answer_text)


        # Step 7: Append verified code only when the user requests code.
        is_code_request = re.search(
            r"\b(write|generate|create|show|give|provide)\b"
            r".*\b(code|query|program|example)\b",
            question,
            re.IGNORECASE
        )

        if (
            knowledge_context
            and knowledge
            and is_code_request
            and not requires_custom_approach
        ):            example = knowledge.get("example")

        if example and example.get("code"):
                verified_section = (
                    "\n\n## Verified Practical Example\n\n"
                    f"**Scenario:** {example['scenario']}\n\n"
                    "```sql\n"
                    f"{example['code']}\n"
                    "```\n\n"
                    "**Expected Result:**\n\n"
                    f"{example.get('output', '')}\n\n"
                    f"**What this demonstrates:** {example.get('result', '')}"
                )

                response = AIMessage(
                    content=str(response.content) + verified_section
                )

        return {
            "messages": [response]
        }


    # Step 7: Build the LangGraph workflow.
    graph = StateGraph(MessagesState)

    graph.add_node("chatbot", chatbot_node)

    graph.add_edge(START, "chatbot")

    chatbot = graph.compile(
        checkpointer=get_memory()
    )

    return chatbot
