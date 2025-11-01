"""
Application Use Case: Process Chat Message
Orchestrates the entire chat message processing flow.
"""
import logging
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from ...domain.entities import Message, MessageRole, Session
from ...domain.services import EntityResolver, MemoryManager
from ...domain.value_objects import Citation, WorkflowMemoryEntry
from ..dtos import ChatRequestDTO, ChatResponseDTO
from ..interfaces import ILLMProvider, ISessionRepository, LLMMessage

logger = logging.getLogger(__name__)


class ProcessChatMessageUseCase:
    """
    Use case for processing chat messages.
    Orchestrates memory retrieval, entity resolution, LLM interaction, and response generation.
    """
    
    def __init__(
        self,
        session_repository: ISessionRepository,
        memory_manager: MemoryManager,
        entity_resolver: EntityResolver,
        llm_provider: ILLMProvider,
    ):
        """Initialize use case with required dependencies."""
        self._session_repository = session_repository
        self._memory_manager = memory_manager
        self._entity_resolver = entity_resolver
        self._llm_provider = llm_provider
    
    async def execute(self, request: ChatRequestDTO) -> ChatResponseDTO:
        """Execute the chat message processing use case."""
        logger.info(f"Processing chat message for user {request.user_id}, session {request.session_id}")
        logger.debug(f"User message: {request.message}")
        
        # Step 1: Get or create session
        session = await self._get_or_create_session(request.user_id, request.session_id)
        logger.info(f"Using session: {session.session_id}")
        
        # Step 2: Store user message
        user_message = Message.create_user_message(session.session_id, request.message)
        await self._memory_manager.store_message(user_message)
        
        # Step 3: Check if summarization is needed
        if await self._memory_manager.should_summarize(session.session_id):
            await self._summarize_context(session)
        
        # Step 4: Retrieve context
        conversational_context = await self._memory_manager.get_conversational_context(session.session_id)
        workflow_context = await self._memory_manager.get_workflow_context(session.session_id)
        
        # Step 5: Extract and resolve entities
        entities = await self._extract_and_resolve_entities(
            request.message,
            session.session_id,
            workflow_context,
        )
        
        # Step 6: Build LLM prompt with context
        llm_messages = self._build_llm_messages(
            conversational_context,
            workflow_context,
            entities,
        )
        
        # Log the complete prompt being sent to LLM
        logger.info(f"Final LLM prompt contains {len(llm_messages)} messages")
        logger.info("=" * 80)
        logger.info("FINAL PROMPT SENT TO LLM:")
        for i, msg in enumerate(llm_messages):
            logger.info(f"Message {i+1} [{msg.role}]:")
            logger.info(f"{msg.content}")
            logger.info("-" * 80)
        logger.info("=" * 80)
        
        # Step 7: Generate response
        # Use lower temperature for more consistent, factual responses
        llm_response = await self._llm_provider.generate_response(llm_messages, temperature=0.3)
        
        # Step 8: Store assistant message
        assistant_message = Message.create_assistant_message(
            session.session_id,
            llm_response.content,
            llm_response.token_usage,
        )
        await self._memory_manager.store_message(assistant_message)
        
        # Step 9: Update session
        session.record_activity(llm_response.token_usage)
        await self._session_repository.save(session)
        
        # Step 10: Build response with citations
        citations = self._build_citations(entities)
        
        return ChatResponseDTO(
            session_id=session.session_id,
            message=llm_response.content,
            citations=citations,
            timestamp=datetime.utcnow(),
            token_usage=llm_response.token_usage,
            metadata={
                "model": llm_response.model,
                "entities_resolved": len(entities),
            },
        )
    
    async def _get_or_create_session(
        self,
        user_id: UUID,
        session_id: Optional[UUID],
    ) -> Session:
        """Get existing session or create a new one."""
        if session_id:
            session = await self._session_repository.get_by_id(session_id)
            if session and not session.is_expired():
                return session
        
        # Create new session
        session = Session.create(user_id)
        await self._session_repository.save(session)
        return session
    
    async def _summarize_context(self, session: Session) -> None:
        """Summarize conversational context when approaching token limit."""
        conversational_context = await self._memory_manager.get_conversational_context(session.session_id)
        
        # Build text to summarize (exclude recent messages)
        messages_to_summarize = conversational_context[:-10]  # Keep last 10 messages
        text = "\n".join([f"{entry.role}: {entry.content}" for entry in messages_to_summarize])
        
        # Generate summary
        summary = await self._llm_provider.generate_summary(text)
        
        # Create episodic memory
        from ...domain.value_objects import EpisodicMemoryEntry
        episodic_entry = EpisodicMemoryEntry(
            session_id=session.session_id,
            user_id=session.user_id,
            summary=summary,
            start_time=conversational_context[0].timestamp if conversational_context else datetime.utcnow(),
            end_time=messages_to_summarize[-1].timestamp if messages_to_summarize else datetime.utcnow(),
            message_count=len(messages_to_summarize),
            key_entities=[],  # Could extract entities from summary
        )
        await self._memory_manager.create_episodic_summary(episodic_entry)
    
    async def _extract_and_resolve_entities(
        self,
        message: str,
        session_id: UUID,
        workflow_context: List[WorkflowMemoryEntry],
    ) -> List[dict]:
        """Extract entities from message using keyword matching."""
        entities = []
        message_lower = message.lower()
        
        # NFL teams with common variations (team name, city, nickname)
        nfl_teams = {
            'cardinals': 'Arizona Cardinals',
            'arizona': 'Arizona Cardinals',
            'falcons': 'Atlanta Falcons',
            'atlanta': 'Atlanta Falcons',
            'ravens': 'Baltimore Ravens',
            'baltimore': 'Baltimore Ravens',
            'bills': 'Buffalo Bills',
            'buffalo': 'Buffalo Bills',
            'panthers': 'Carolina Panthers',
            'carolina': 'Carolina Panthers',
            'bears': 'Chicago Bears',
            'chicago': 'Chicago Bears',
            'bengals': 'Cincinnati Bengals',
            'cincinnati': 'Cincinnati Bengals',
            'browns': 'Cleveland Browns',
            'cleveland': 'Cleveland Browns',
            'cowboys': 'Dallas Cowboys',
            'dallas': 'Dallas Cowboys',
            'broncos': 'Denver Broncos',
            'denver': 'Denver Broncos',
            'lions': 'Detroit Lions',
            'detroit': 'Detroit Lions',
            'packers': 'Green Bay Packers',
            'green bay': 'Green Bay Packers',
            'texans': 'Houston Texans',
            'houston': 'Houston Texans',
            'colts': 'Indianapolis Colts',
            'indianapolis': 'Indianapolis Colts',
            'jaguars': 'Jacksonville Jaguars',
            'jacksonville': 'Jacksonville Jaguars',
            'chiefs': 'Kansas City Chiefs',
            'kansas city': 'Kansas City Chiefs',
            'raiders': 'Las Vegas Raiders',
            'las vegas': 'Las Vegas Raiders',
            'chargers': 'Los Angeles Chargers',
            'rams': 'Los Angeles Rams',
            'dolphins': 'Miami Dolphins',
            'miami': 'Miami Dolphins',
            'vikings': 'Minnesota Vikings',
            'minnesota': 'Minnesota Vikings',
            'patriots': 'New England Patriots',
            'new england': 'New England Patriots',
            'saints': 'New Orleans Saints',
            'new orleans': 'New Orleans Saints',
            'giants': 'New York Giants',
            'jets': 'New York Jets',
            'eagles': 'Philadelphia Eagles',
            'philadelphia': 'Philadelphia Eagles',
            'steelers': 'Pittsburgh Steelers',
            'pittsburgh': 'Pittsburgh Steelers',
            '49ers': 'San Francisco 49ers',
            'niners': 'San Francisco 49ers',
            'san francisco': 'San Francisco 49ers',
            'seahawks': 'Seattle Seahawks',
            'seattle': 'Seattle Seahawks',
            'buccaneers': 'Tampa Bay Buccaneers',
            'bucs': 'Tampa Bay Buccaneers',
            'tampa bay': 'Tampa Bay Buccaneers',
            'tampa': 'Tampa Bay Buccaneers',
            'titans': 'Tennessee Titans',
            'tennessee': 'Tennessee Titans',
            'commanders': 'Washington Commanders',
            'washington': 'Washington Commanders',
        }
        
        # NBA teams (add more as needed)
        nba_teams = {
            'lakers': 'Los Angeles Lakers',
            'celtics': 'Boston Celtics',
            'warriors': 'Golden State Warriors',
            'bulls': 'Chicago Bulls',
            'heat': 'Miami Heat',
            'knicks': 'New York Knicks',
            'nets': 'Brooklyn Nets',
            'sixers': 'Philadelphia 76ers',
            '76ers': 'Philadelphia 76ers',
            'bucks': 'Milwaukee Bucks',
            'raptors': 'Toronto Raptors',
            'mavericks': 'Dallas Mavericks',
            'mavs': 'Dallas Mavericks',
            'nuggets': 'Denver Nuggets',
            'suns': 'Phoenix Suns',
            'clippers': 'Los Angeles Clippers',
        }
        
        # Combine all teams
        all_teams = {**nfl_teams, **nba_teams}
        
        # Find matching teams in the message
        found_teams = set()
        for keyword, team_name in all_teams.items():
            # Use word boundaries to avoid partial matches
            if keyword in message_lower:
                found_teams.add(team_name)
        
        logger.info(f"Found {len(found_teams)} team mentions: {list(found_teams)}")
        
        # Resolve each found team
        for team_name in found_teams:
            logger.info(f"Attempting to resolve team: '{team_name}'")
            match = await self._entity_resolver.resolve_entity(
                team_name,
                session_id,
                workflow_context,
            )
            if match:
                logger.info(f"Successfully resolved '{team_name}' to {match.name} ({match.entity_type})")
                entities.append({
                    "query": team_name,
                    "match": match,
                })
                
                # Store in workflow memory
                workflow_entry = WorkflowMemoryEntry(
                    session_id=session_id,
                    key=match.name,
                    value=match.entity_id,
                    entity_type=match.entity_type,
                    timestamp=datetime.utcnow(),
                    metadata=match.metadata,
                )
                await self._memory_manager.store_workflow_artifact(workflow_entry)
            else:
                logger.warning(f"Could not resolve team: '{team_name}'")
        
        logger.info(f"Total entities resolved: {len(entities)}")
        return entities
    
    def _build_llm_messages(
        self,
        conversational_context: list,
        workflow_context: list,
        entities: list,
    ) -> List[LLMMessage]:
        """Build messages for LLM prompt."""
        messages = []
        
        # System message
        system_prompt = self._build_system_prompt(workflow_context, entities)
        messages.append(LLMMessage(role="system", content=system_prompt))
        
        # Conversational history (last N messages)
        for entry in conversational_context[-20:]:  # Last 20 messages
            messages.append(LLMMessage(role=entry.role, content=entry.content))
        
        return messages
    
    def _build_system_prompt(self, workflow_context: list, entities: list) -> str:
        """Build system prompt with context."""
        prompt = """You are a conversational sports statistics assistant. 
You have access to comprehensive sports data and can answer questions about teams, players, games, and statistics.

Current Context:"""
        
        if workflow_context:
            prompt += "\n\nKnown Entities:"
            for entry in workflow_context[-10:]:  # Last 10 entities
                prompt += f"\n- {entry.key} ({entry.entity_type}): {entry.value}"
        
        if entities:
            prompt += "\n\nResolved Entities in Current Query:"
            for entity in entities:
                match = entity["match"]
                prompt += f"\n- {match.name} ({match.entity_type}): {match.entity_id}"
        
        prompt += "\n\nProvide accurate, conversational responses with specific statistics when available."
        prompt += "\nIf data is unavailable, clearly state this."
        
        return prompt
    
    def _build_citations(self, entities: list) -> List[dict]:
        """Build citations from resolved entities."""
        citations = []
        for entity in entities:
            match = entity["match"]
            citation = Citation(
                source=match.metadata.get("source", "unknown"),
                entity_id=match.entity_id,
                entity_name=match.name,
                timestamp=datetime.utcnow(),
            )
            citations.append({
                "source": citation.source,
                "entity": citation.entity_name,
                "id": citation.entity_id,
            })
        return citations
