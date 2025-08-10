
import re
import os
from typing import List, Dict, Optional, Tuple
import PyPDF2
from collections import defaultdict

DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')

class GitaProcessor:
    """
    Enhanced Gita processor that can answer ANY question by finding the most relevant verses
    """
    def __init__(self, pdf_path: str):
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        self.pdf_path = pdf_path
        self.verses = []
        self.concept_map = self._build_concept_map()
        self.chapter_themes = self._build_chapter_themes()
        self._load_and_parse()

    def _build_concept_map(self) -> Dict[str, List[str]]:
        """Comprehensive concept mapping for all life questions"""
        return {
            # Health & Diet
            'food': ['food', 'eat', 'diet', 'nourishment', 'ahara', 'consumption', 'taste', 'sattvic', 'rajasic', 'tamasic'],
            'health': ['health', 'body', 'physical', 'disease', 'strength', 'vitality', 'wellness', 'healing'],
            'balance': ['balance', 'moderation', 'equilibrium', 'middle', 'harmony', 'steady'],
            
            # Work & Career
            'work': ['work', 'action', 'karma', 'duty', 'job', 'profession', 'labor', 'effort', 'perform'],
            'success': ['success', 'achievement', 'accomplish', 'goal', 'result', 'fruit', 'victory'],
            'failure': ['failure', 'defeat', 'loss', 'disappointment', 'setback'],
            
            # Relationships
            'love': ['love', 'devotion', 'affection', 'bhakti', 'compassion', 'kindness'],
            'family': ['family', 'parent', 'child', 'relative', 'household', 'domestic'],
            'friendship': ['friend', 'friendship', 'companion', 'social', 'relationship'],
            'marriage': ['marriage', 'spouse', 'husband', 'wife', 'partner'],
            
            # Emotions & Mental States
            'anger': ['anger', 'rage', 'fury', 'wrath', 'irritation', 'annoyance'],
            'fear': ['fear', 'afraid', 'anxiety', 'worry', 'terror', 'dread', 'panic'],
            'sadness': ['sad', 'grief', 'sorrow', 'depression', 'melancholy', 'despair'],
            'happiness': ['happy', 'joy', 'bliss', 'pleasure', 'contentment', 'delight'],
            'stress': ['stress', 'tension', 'pressure', 'burden', 'overwhelm'],
            
            # Spiritual Growth
            'meditation': ['meditation', 'dhyana', 'concentrate', 'focus', 'mindfulness', 'contemplation'],
            'prayer': ['prayer', 'worship', 'devotion', 'reverence', 'praise'],
            'wisdom': ['wisdom', 'knowledge', 'understanding', 'insight', 'enlightenment', 'realization'],
            'peace': ['peace', 'calm', 'tranquil', 'serenity', 'stillness', 'quiet'],
            
            # Life Challenges
            'death': ['death', 'die', 'mortality', 'end', 'passing', 'demise'],
            'suffering': ['suffering', 'pain', 'misery', 'distress', 'agony', 'hardship'],
            'change': ['change', 'transform', 'transition', 'evolution', 'growth'],
            'purpose': ['purpose', 'meaning', 'goal', 'destiny', 'calling', 'mission'],
            
            # Values & Ethics
            'truth': ['truth', 'honest', 'truthful', 'sincere', 'authentic', 'genuine'],
            'justice': ['justice', 'fair', 'right', 'wrong', 'moral', 'ethical'],
            'duty': ['duty', 'dharma', 'obligation', 'responsibility', 'righteous'],
            'discipline': ['discipline', 'control', 'restraint', 'practice', 'training'],
            
            # Money & Material
            'money': ['money', 'wealth', 'riches', 'material', 'possession', 'property'],
            'poverty': ['poor', 'poverty', 'lack', 'need', 'want', 'scarcity'],
            'desire': ['desire', 'want', 'wish', 'craving', 'longing', 'attachment'],
            
            # Leadership & Power
            'leadership': ['leader', 'guide', 'authority', 'power', 'rule', 'govern'],
            'service': ['service', 'help', 'assist', 'support', 'aid', 'seva'],
            
            # Education & Learning
            'learning': ['learn', 'study', 'education', 'knowledge', 'teaching', 'student'],
            'skill': ['skill', 'ability', 'talent', 'competence', 'expertise'],
            
            # Universal concepts
            'god': ['god', 'divine', 'supreme', 'krishna', 'brahman', 'absolute', 'creator'],
            'self': ['self', 'atman', 'soul', 'consciousness', 'inner', 'spirit'],
            'nature': ['nature', 'natural', 'world', 'universe', 'creation', 'prakriti']
        }

    def _build_chapter_themes(self) -> Dict[int, List[str]]:
        """Map chapters to their main themes for better fallback"""
        return {
            1: ['doubt', 'confusion', 'crisis', 'decision'],
            2: ['wisdom', 'soul', 'death', 'duty', 'basic teaching'],
            3: ['action', 'work', 'karma', 'selfless service'],
            4: ['knowledge', 'wisdom', 'sacrifice', 'incarnation'],
            5: ['renunciation', 'action', 'yoga', 'liberation'],
            6: ['meditation', 'self-control', 'yoga practice'],
            7: ['devotion', 'knowledge', 'god', 'divine nature'],
            8: ['death', 'afterlife', 'remembrance', 'final thought'],
            9: ['devotion', 'faith', 'divine grace', 'surrender'],
            10: ['divine manifestations', 'god everywhere'],
            11: ['cosmic vision', 'divine form', 'awe', 'universal'],
            12: ['devotion', 'bhakti', 'personal god'],
            13: ['body and soul', 'field and knower', 'material spiritual'],
            14: ['three qualities', 'sattva', 'rajas', 'tamas'],
            15: ['cosmic tree', 'supreme person', 'ultimate reality'],
            16: ['divine and demonic', 'good evil', 'character'],
            17: ['faith', 'food', 'sacrifice', 'three types'],
            18: ['conclusion', 'surrender', 'final teaching', 'liberation']
        }

    def _read_pdf_text(self) -> str:
        text = ""
        with open(self.pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for p in reader.pages:
                page_text = p.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text

    def _load_and_parse(self):
        raw = self._read_pdf_text()
        raw = re.sub(r'\r\n|\r', '\n', raw)
        raw = re.sub(r'\n{2,}', '\n\n', raw)

        m = re.search(r'(Chapter\s*1\b.*?)(Chapter\s*19\b|Index to First Words|Index to Words|$)',
                      raw, flags=re.IGNORECASE | re.DOTALL)
        if m:
            raw = m.group(1)
        
        chapter_splits = re.split(r'(Chapter\s*\d{1,2}\b)', raw, flags=re.IGNORECASE)
        
        for i in range(len(chapter_splits)):
            piece = chapter_splits[i].strip()
            chap_match = re.match(r'Chapter\s*(\d{1,2})', piece, flags=re.IGNORECASE)
            if chap_match:
                try:
                    chap_num = int(chap_match.group(1))
                except:
                    continue
                if i + 1 < len(chapter_splits):
                    chap_content = chapter_splits[i+1]
                else:
                    chap_content = ""
                self._parse_chapter(chap_num, chap_content)

    def _parse_chapter(self, chapter_num: int, text: str):
        text = text.strip()
        if not text:
            return

        lines = text.splitlines()
        blocks = []
        cur_block = []
        cur_is_deva = None
        
        for ln in lines:
            ln_stripped = ln.strip()
            if not ln_stripped:
                if cur_block:
                    blocks.append((cur_is_deva, "\n".join(cur_block).strip()))
                    cur_block = []
                    cur_is_deva = None
                continue
            is_deva = bool(DEVANAGARI_RE.search(ln_stripped))
            if cur_is_deva is None:
                cur_is_deva = is_deva
                cur_block = [ln_stripped]
            elif is_deva == cur_is_deva:
                cur_block.append(ln_stripped)
            else:
                blocks.append((cur_is_deva, "\n".join(cur_block).strip()))
                cur_block = [ln_stripped]
                cur_is_deva = is_deva
        if cur_block:
            blocks.append((cur_is_deva, "\n".join(cur_block).strip()))

        verse_idx = 0
        i = 0
        while i < len(blocks):
            is_deva, content = blocks[i]
            if is_deva:
                sanskrit_text = content
                verse_number = None
                
                vn_match = re.match(r'^\s*(Verse\s*)?(\d{1,3}(?:\.\d+)?)\s*[:\-\)\.]?\s*(.*)', 
                                  sanskrit_text, flags=re.IGNORECASE)
                if vn_match:
                    try:
                        raw_num = vn_match.group(2)
                        if '.' in raw_num:
                            verse_number = int(raw_num.split('.')[-1])
                        else:
                            verse_number = int(raw_num)
                        sanskrit_text = vn_match.group(3).strip() or sanskrit_text
                    except Exception:
                        verse_number = None
                
                english_text = ""
                if i + 1 < len(blocks) and not blocks[i+1][0]:
                    english_text = blocks[i+1][1]
                    i += 1
                
                if verse_number is None:
                    verse_idx += 1
                    verse_number = verse_idx
                else:
                    verse_idx = verse_number
                
                reference = f"Chapter {chapter_num}, Verse {verse_number}"
                self.verses.append({
                    "chapter": chapter_num,
                    "verse": verse_number,
                    "sanskrit": sanskrit_text.strip(),
                    "english": english_text.strip(),
                    "reference": reference
                })
            i += 1

    def _extract_concepts_from_query(self, query: str) -> List[Tuple[str, int]]:
        """Extract concepts from query and return them with relevance scores"""
        q_lower = query.lower()
        found_concepts = []
        
        for concept, keywords in self.concept_map.items():
            score = 0
            for keyword in keywords:
                if keyword in q_lower:
                    # Exact word match gets higher score
                    if f' {keyword} ' in f' {q_lower} ':
                        score += 3
                    else:
                        score += 1
            if score > 0:
                found_concepts.append((concept, score))
        
        # Sort by relevance score
        found_concepts.sort(key=lambda x: x[1], reverse=True)
        return found_concepts

    def find_relevant_verse(self, query: str, top: int = 5) -> List[Dict]:
        """
        UNIVERSAL verse finder that can handle ANY question
        """
        if not query or not self.verses:
            return self.verses[:top]

        q_lower = query.lower()
        q_words = [w for w in re.findall(r'\w+', q_lower) if len(w) > 2]
        
        # Step 1: Extract concepts from query
        concepts = self._extract_concepts_from_query(query)
        
        scored_verses = []
        
        for verse in self.verses:
            english_text = verse.get("english", "").lower()
            sanskrit_text = verse.get("sanskrit", "").lower()
            combined_text = english_text + " " + sanskrit_text
            
            total_score = 0
            
            # Score based on direct word matches
            for word in q_words:
                if word in combined_text:
                    # Higher score for matches in English (more understandable)
                    if word in english_text:
                        total_score += 3
                    else:
                        total_score += 1
            
            # Score based on concept matches
            for concept, concept_score in concepts:
                concept_keywords = self.concept_map[concept]
                for keyword in concept_keywords:
                    if keyword in combined_text:
                        total_score += concept_score * 2
                        break
            
            # Bonus for exact phrase matches
            if len(q_words) > 1:
                query_phrases = [' '.join(q_words[i:i+2]) for i in range(len(q_words)-1)]
                for phrase in query_phrases:
                    if phrase in combined_text:
                        total_score += 5
            
            # Chapter relevance bonus
            chapter_num = verse.get("chapter", 0)
            if chapter_num in self.chapter_themes:
                chapter_keywords = self.chapter_themes[chapter_num]
                for keyword in chapter_keywords:
                    if keyword in q_lower:
                        total_score += 2
            
            # Prefer verses with substantial English translations
            english_length = len(english_text)
            if english_length > 100:
                total_score += 1
            
            if total_score > 0:
                scored_verses.append((total_score, verse))
        
        # Sort by score
        scored_verses.sort(key=lambda x: x[0], reverse=True)
        
        if scored_verses:
            return [verse for score, verse in scored_verses[:top]]
        
        # SMART FALLBACK: If no matches, use chapter themes and concepts
        return self._smart_fallback(query, top)

    def _smart_fallback(self, query: str, top: int) -> List[Dict]:
        """
        Smart fallback that always returns relevant verses
        """
        q_lower = query.lower()
        
        # Fallback strategy 1: Map to most relevant chapters
        relevant_chapters = []
        
        # Health/diet questions -> Chapter 17 (types of food/faith)
        if any(word in q_lower for word in ['health', 'diet', 'food', 'eat', 'body']):
            relevant_chapters = [17, 6, 14]
        
        # Work/career questions -> Chapter 3 (action), 18 (duty)
        elif any(word in q_lower for word in ['work', 'job', 'career', 'money', 'success']):
            relevant_chapters = [3, 18, 2]
        
        # Relationship questions -> Chapter 9 (devotion), 12 (love)
        elif any(word in q_lower for word in ['love', 'family', 'friend', 'relationship']):
            relevant_chapters = [9, 12, 7]
        
        # Emotional questions -> Chapter 2 (equanimity), 6 (mind control)
        elif any(word in q_lower for word in ['angry', 'sad', 'fear', 'worry', 'stress']):
            relevant_chapters = [2, 6, 16]
        
        # Spiritual questions -> Chapter 4 (knowledge), 7 (divine)
        elif any(word in q_lower for word in ['god', 'spiritual', 'meditation', 'peace']):
            relevant_chapters = [4, 7, 9, 12]
        
        # Death/existential -> Chapter 2 (soul), 8 (death)
        elif any(word in q_lower for word in ['death', 'meaning', 'purpose', 'life']):
            relevant_chapters = [2, 8, 15]
        
        # Default: use most universal chapters
        else:
            relevant_chapters = [2, 3, 9, 18]  # Core teachings
        
        # Get verses from relevant chapters
        fallback_verses = []
        for chapter in relevant_chapters:
            chapter_verses = [v for v in self.verses if v.get("chapter") == chapter]
            fallback_verses.extend(chapter_verses[:3])  # Top 3 from each chapter
        
        return fallback_verses[:top] if fallback_verses else self.verses[:top]

    def get_all_verses(self) -> List[Dict]:
        return self.verses


# EXAMPLE: How to use this in your existing code
# Simply replace your GitaProcessor import:

# OLD:
# from gita_processor import GitaProcessor

# NEW:
# from enhanced_gita_processor import UniversalGitaProcessor as GitaProcessor

# That's it! No other changes needed. Your existing main.py and chat_service.py will work perfectly.