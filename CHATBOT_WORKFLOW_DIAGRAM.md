# AI Outfit Chatbot - Complete Workflow Diagram

## Overview
This document provides a comprehensive flowchart of how user queries are processed through the chatbot system, considering all agentic concepts and graph-based processing.

## Architecture Components

### Core Components:
- **LangGraph State Machine**: Single-node graph with state management
- **ChatState**: TypedDict containing messages, user context, wardrobe items, selected items, and outfit stage
- **Tool System**: 4 tools bound to LLM (wardrobe_search, search_top_wear, search_bottom_wear, store_selected_item)
- **Auto-triggers**: Intelligent fallback mechanisms for wardrobe searches

---

## Complete Workflow Diagram (Mermaid Flowchart)

```mermaid
flowchart TD
    Start([User Sends Query]) --> PrepState["State Preparer<br/>prepare_chat_state"]
    
    PrepState --> InitState{"Initialize<br/>ChatState"}
    InitState -->|Create State| StateCreated["ChatState Created<br/>messages List user_id str<br/>user_context Dict<br/>wardrobe_items None<br/>final_response None<br/>selected_items None<br/>outfit_stage None"]
    
    StateCreated --> GraphEntry["LangGraph Entry Point<br/>build_chat_graph"]
    
    GraphEntry --> ProcessNode["Graph Node<br/>process_query"]
    
    ProcessNode --> Orchestrate["Query Orchestrator<br/>orchestrate_query_processing"]
    
    Orchestrate --> GetSystemPrompt["Get System Prompt<br/>get_fashion_assistant_system_prompt"]
    
    GetSystemPrompt --> LLMInitial["LLM Response Generator<br/>get_llm_response"]
    
    LLMInitial --> LLMWithTools["Gemini 2.0 Flash<br/>with Tools Bound"]
    
    LLMWithTools --> CheckResponse{"LLM Response<br/>Contains<br/>Tool Calls?"}
    
    CheckResponse -->|Yes Has tool_calls| ProcessTools["Tool Processor<br/>process_tools_and_triggers"]
    CheckResponse -->|No Text only| NoToolsPath[No Tool Execution Path]
    
    ProcessTools --> CheckAutoTrigger{"Should Auto-Trigger<br/>Wardrobe Search?"}
    
    CheckAutoTrigger -->|Yes User said wardrobe<br/>but no tool called| AutoTrigger["Wardrobe Trigger<br/>auto_trigger_top_wear_search"]
    
    AutoTrigger --> AutoSearch["Auto Search Top Wear<br/>Extract occasion from history<br/>Default to casual"]
    
    AutoSearch --> ExecuteTools[Execute Tool Calls]
    
    CheckAutoTrigger -->|No Normal flow| ExecuteTools
    NoToolsPath --> ValidateItems
    
    ExecuteTools --> ToolRouter{"Tool Router<br/>execute_tool_call"}
    
    ToolRouter -->|wardrobe_search_tool| WardrobeHandler["Wardrobe Handler<br/>handle_wardrobe_search"]
    ToolRouter -->|search_top_wear| TopWearHandler["Top Wear Handler<br/>handle_search_top_wear"]
    ToolRouter -->|search_bottom_wear| BottomWearHandler["Bottom Wear Handler<br/>handle_search_bottom_wear"]
    ToolRouter -->|store_selected_item| StoreHandler["Store Item Handler<br/>handle_store_selected_item"]
    
    WardrobeHandler --> WardrobeSearch["Wardrobe Search Tool<br/>Search with query<br/>category limit"]
    TopWearHandler --> TopSearch["Top Wear Tool<br/>Search for tops<br/>by occasion"]
    BottomWearHandler --> BottomSearch["Bottom Wear Tool<br/>Search for bottoms<br/>matching selected top"]
    StoreHandler --> StoreItem["Store Selected Item<br/>Save to selected_items<br/>state"]
    
    WardrobeSearch --> VectorSearch1["Qdrant Vector Search<br/>semantic search<br/>with filters"]
    TopSearch --> VectorSearch2["Qdrant Vector Search<br/>filtered by top categories"]
    BottomSearch --> VectorSearch3["Qdrant Vector Search<br/>filtered by bottom categories<br/>plus color style matching"]
    
    VectorSearch1 --> CollectItems[Collect Wardrobe Items]
    VectorSearch2 --> CollectItems
    VectorSearch3 --> CollectItems
    StoreItem --> UpdateState["Update State<br/>selected_items<br/>outfit_stage"]
    
    CollectItems --> UpdateState
    
    UpdateState --> ValidateItems{"Item Validator<br/>validate_wardrobe_items"}
    
    ValidateItems -->|Valid items found| HasItems[Has Wardrobe Items]
    ValidateItems -->|No valid items| NoValidItems[No Valid Items Found]
    
    HasItems --> GenerateFinal["Response Generator<br/>generate_final_response"]
    
    GenerateFinal --> BuildContext["Build Wardrobe Context<br/>get_wardrobe_search_context_prompt"]
    
    BuildContext --> IncludeSelected{"Selected Items<br/>in State?"}
    
    IncludeSelected -->|Has top selected| AddTopContext["Add Selected Top<br/>to Context"]
    IncludeSelected -->|No selection| FinalLLM["Final LLM Call<br/>Base Gemini LLM<br/>with context"]
    
    AddTopContext --> FinalLLM
    
    FinalLLM --> FormatResponse["Format Response<br/>Numbered options<br/>with exact item details"]
    
    FormatResponse --> UpdateFinalState["Update Final State<br/>final_response str<br/>wardrobe_items List<br/>selected_items Dict<br/>outfit_stage str"]
    
    NoValidItems --> NoItemsResponse["Generate No Items Response<br/>generate_no_items_response"]
    NoItemsResponse --> UpdateFinalState
    
    NoToolsPath --> NoItemsResponse
    
    UpdateFinalState --> GraphExit["Graph Exit<br/>Return Final State"]
    
    GraphExit --> ReturnResponse["Return Response Dict<br/>response str<br/>wardrobe_items List<br/>selected_items Dict<br/>outfit_stage str<br/>intent str"]
    
    ReturnResponse --> End([Return to User])
    
    style Start fill:#e1f5ff
    style End fill:#e1f5ff
    style GraphEntry fill:#fff4e1
    style ProcessNode fill:#fff4e1
    style LLMWithTools fill:#ffe1f5
    style ToolRouter fill:#e1ffe1
    style VectorSearch1 fill:#f5e1ff
    style VectorSearch2 fill:#f5e1ff
    style VectorSearch3 fill:#f5e1ff
    style FinalLLM fill:#ffe1f5
    style ReturnResponse fill:#e1f5ff
```

---

## Detailed Scenario-Based Workflows

### Scenario 1: General Fashion Query (No Tool Calls)

```mermaid
flowchart LR
    A[User: "What colors go with blue?"] --> B[LLM Response:<br/>No tool calls]
    B --> C[Generate No Items Response]
    C --> D[Return General Fashion Advice]
```

### Scenario 2: Wardrobe Search Query

```mermaid
flowchart LR
    A[User: "Find blue jeans"] --> B[LLM Calls:<br/>wardrobe_search_tool]
    B --> C[Handler Executes:<br/>Search Qdrant]
    C --> D[Items Found] --> E[Validate Items]
    E --> F[Generate Response<br/>with Items]
    F --> G[Return: 5 blue jeans<br/>with details]
```

### Scenario 3: Outfit Building - Top Selection

```mermaid
flowchart LR
    A[User: "I want outfit for concert"] --> B[LLM Asks:<br/>Wardrobe or general?]
    B --> C[User: "from wardrobe"] --> D[LLM Calls:<br/>search_top_wear]
    D --> E[Search Tops<br/>for 'concert']
    E --> F[5 Top Options Found]
    F --> G[Present Options 1-5]
    G --> H[User Selects Option 2]
    H --> I[Store Selected Item]
    I --> J[State: outfit_stage =<br/>"tops_selected"]
```

### Scenario 4: Outfit Building - Bottom Selection

```mermaid
flowchart LR
    A[Top Selected] --> B[LLM Calls:<br/>search_bottom_wear]
    B --> C[Search Bottoms<br/>Matching Selected Top]
    C --> D[5 Bottom Options Found]
    D --> E[Present Options<br/>with Matching Logic]
    E --> F[User Selects Option 3]
    F --> G[Store Selected Bottom]
    G --> H[State: outfit_stage =<br/>"complete"]
```

### Scenario 5: Auto-Trigger Wardrobe Search

```mermaid
flowchart LR
    A[User: "from wardrobe"] --> B{LLM Called<br/>search_top_wear?}
    B -->|No| C[Auto-Trigger Detected]
    C --> D[Extract Occasion<br/>from History]
    D --> E[Auto Call:<br/>search_top_wear]
    E --> F[Search & Return Items]
    B -->|Yes| F
```

---

## State Management Flow

```mermaid
stateDiagram-v2
    [*] --> Initial: User Query
    Initial: messages: List<br/>user_id: str<br/>wardrobe_items: None<br/>final_response: None
    
    Initial --> Processing: Graph Invoke
    Processing: Processing Query<br/>with LLM & Tools
    
    Processing --> ToolExecution: Tool Calls Detected
    Processing --> ResponseGen: No Tools
    
    ToolExecution: Executing Tools<br/>Searching Wardrobe
    
    ToolExecution --> Validating: Items Found
    Validating: Validating Item<br/>Structure
    
    Validating --> ResponseGen: Valid Items
    Validating --> NoItems: Invalid/Empty
    
    ResponseGen: Generating Final<br/>Response with Context
    
    ResponseGen --> Final: Response Ready
    NoItems --> Final: No Items Response
    
    Final: final_response: str<br/>wardrobe_items: List<br/>selected_items: Dict<br/>outfit_stage: str
    
    Final --> [*]: Return to User
```

---

## Tool Execution Flow

```mermaid
flowchart TD
    ToolCall[Tool Call Detected] --> Router{Which Tool?}
    
    Router -->|wardrobe_search_tool| WS[Wardrobe Search]
    Router -->|search_top_wear| TW[Top Wear Search]
    Router -->|search_bottom_wear| BW[Bottom Wear Search]
    Router -->|store_selected_item| ST[Store Selected]
    
    WS --> WSHandler[Handler:<br/>Extract query, limit, category]
    WSHandler --> WSInvoke[Tool Invoke:<br/>search_wardrobe_items]
    
    TW --> TWHandler[Handler:<br/>Extract occasion]
    TWHandler --> TWInvoke[Tool Invoke:<br/>Search + Filter Top Categories]
    
    BW --> BWHandler[Handler:<br/>Get selected_top<br/>from state]
    BWHandler --> BWInvoke[Tool Invoke:<br/>Search + Filter Bottom<br/>+ Match Top Style]
    
    ST --> STHandler[Handler:<br/>Find item in<br/>recent_results]
    STHandler --> STUpdate[Update selected_items<br/>Set outfit_stage]
    
    WSInvoke --> VectorDB[Qdrant Vector DB]
    TWInvoke --> VectorDB
    BWInvoke --> VectorDB
    
    VectorDB --> Results[Search Results]
    STUpdate --> StateUpdate[Update ChatState]
    Results --> StateUpdate
    
    StateUpdate --> Continue[Continue Processing]
```

---

## Graph Structure (LangGraph)

```mermaid
graph LR
    Entry[Entry Point] --> Node1[process_query Node]
    Node1 --> END[END]
    
    Node1 -->|State Passed| State["ChatState<br/>TypedDict"]
    State -->|State Updated| Node1
    
    style Entry fill:#90EE90
    style Node1 fill:#FFD700
    style END fill:#FF6B6B
    style State fill:#87CEEB
```

**Graph Components:**
- **Entry Point**: `build_chat_graph()` sets entry to `process_query`
- **Single Node**: `process_query` wrapper calls `process_query()` function
- **State Flow**: State is passed through node and updated in-place
- **Edge**: Direct edge from `process_query` to `END`
- **Compilation**: Graph is compiled and invoked asynchronously

---

## Key Decision Points

### 1. Tool Call Detection
- **Condition**: `hasattr(response, 'tool_calls') and response.tool_calls`
- **Path A**: Execute tools → Validate → Generate response
- **Path B**: Generate no-items response

### 2. Auto-Trigger Detection
- **Condition**: User message contains "wardrobe" keywords AND LLM didn't call `search_top_wear`
- **Action**: Automatically trigger `search_top_wear` with extracted occasion

### 3. Item Validation
- **Condition**: Items must have `item_id` and `category`
- **Path A**: Valid items → Generate context-rich response
- **Path B**: No valid items → Generate fallback response

### 4. Selected Items Context
- **Condition**: `selected_items` contains 'top' or 'bottom'
- **Action**: Include selected item context in final response generation

### 5. Outfit Stage Management
- **Stages**: `None` → `searching_tops` → `tops_selected` → `searching_bottoms` → `complete`
- **Transitions**: Triggered by tool calls and item storage

---

## Data Flow

```
User Input
    ↓
ChatState (messages, user_id, user_context)
    ↓
LLM with Tools (Gemini 2.0 Flash)
    ↓
Tool Calls (Optional)
    ↓
Tool Handlers
    ↓
Qdrant Vector Search
    ↓
Wardrobe Items List
    ↓
Item Validator
    ↓
Response Generator (with Context)
    ↓
Final ChatState (with final_response)
    ↓
Response Dict (returned to API)
```

---

## Error Handling

```mermaid
flowchart TD
    Process[Processing] --> Error{Error<br/>Occurred?}
    
    Error -->|No| Success[Success Path]
    Error -->|Yes| ErrorType{Error Type?}
    
    ErrorType -->|Tool Execution| ToolError[Log Error<br/>Continue with<br/>empty results]
    ErrorType -->|LLM Error| LLMError[Log Error<br/>Return Fallback<br/>Message]
    ErrorType -->|Validation Error| ValidError[Log Warning<br/>Return No Items<br/>Message]
    ErrorType -->|Graph Error| GraphError[Log Error<br/>Return Generic<br/>Error Message]
    
    ToolError --> Fallback[Generate Fallback]
    LLMError --> Fallback
    ValidError --> Fallback
    GraphError --> Fallback
    
    Fallback --> Return[Return Error Response]
    Success --> Return
```

---

## Agentic Concepts Implemented

### 1. **State Management**
- **LangGraph State**: TypedDict structure with annotated lists
- **State Persistence**: State passed through graph nodes
- **State Updates**: In-place updates with operator.add for messages

### 2. **Tool Calling**
- **Function Calling**: LLM decides which tools to call
- **Tool Binding**: Tools bound to LLM at initialization
- **Tool Routing**: Executor routes to appropriate handlers

### 3. **Auto-Triggers (Intelligent Fallbacks)**
- **Conditional Logic**: Detects when LLM should have called tool but didn't
- **Context Extraction**: Extracts occasion from conversation history
- **Auto-Recovery**: Automatically triggers correct tool call

### 4. **Contextual Response Generation**
- **Two-Stage LLM**: Initial tool-calling LLM + Final context-aware LLM
- **Context Building**: Combines wardrobe items, selected items, and history
- **Response Constraints**: Enforces exact item details, no hallucinations

### 5. **Workflow Orchestration**
- **Graph-Based**: Single node graph with state management
- **Modular Components**: Separate handlers, processors, generators
- **Async Processing**: Fully asynchronous workflow

---

## Response Format Examples

### Scenario: Wardrobe Search Result
```json
{
    "response": "Here are some blue jeans from your wardrobe:\n\n1. **Jeans** - Blue (Casual)\n2. **Jeans** - Blue (Formal)\n...",
    "wardrobe_items": [
        {"item_id": "123", "category": "Jeans", "color": "Blue", ...},
        ...
    ],
    "selected_items": {},
    "outfit_stage": null,
    "intent": "llm_determined"
}
```

### Scenario: Outfit Building
```json
{
    "response": "Great choice! Here are bottoms that match your blue shirt:\n\n1. **Jeans** - Dark Blue...",
    "wardrobe_items": [...],
    "selected_items": {
        "top": {"item_id": "456", "category": "Shirt", "color": "Blue", ...}
    },
    "outfit_stage": "tops_selected",
    "intent": "llm_determined"
}
```

---

## Summary

The chatbot workflow is a **state-driven, tool-enabled, graph-based agentic system** that:

1. **Processes queries** through a LangGraph state machine
2. **Intelligently calls tools** based on LLM decisions with auto-trigger fallbacks
3. **Searches wardrobe** using vector similarity search (Qdrant)
4. **Validates and filters** results to ensure quality
5. **Generates contextual responses** using two-stage LLM processing
6. **Manages conversation state** including selected items and outfit building stages
7. **Handles errors gracefully** with fallback responses

The system is designed to be **modular**, **extensible**, and **reliable** with clear separation of concerns across handlers, processors, generators, and validators.

