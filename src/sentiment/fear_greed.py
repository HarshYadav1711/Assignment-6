import json
import os
from enum import IntEnum
from pathlib import Path
from typing import Optional, Tuple


class SentimentLevel(IntEnum):
    EXTREME_FEAR = 0
    FEAR = 1
    NEUTRAL = 2
    GREED = 3
    EXTREME_GREED = 4


class FearGreedIndex:
    DEFAULT_DATA_PATH = Path("data/fear_greed_index.json")
    
    SENTIMENT_THRESHOLDS = {
        SentimentLevel.EXTREME_FEAR: (0, 24),
        SentimentLevel.FEAR: (25, 44),
        SentimentLevel.NEUTRAL: (45, 55),
        SentimentLevel.GREED: (56, 75),
        SentimentLevel.EXTREME_GREED: (76, 100),
    }
    
    RISK_MODIFIERS = {
        SentimentLevel.EXTREME_FEAR: 0.5,
        SentimentLevel.FEAR: 0.75,
        SentimentLevel.NEUTRAL: 1.0,
        SentimentLevel.GREED: 1.25,
        SentimentLevel.EXTREME_GREED: 1.5,
    }
    
    def __init__(self, data_path: Optional[Path] = None):
        self.data_path = data_path or self._get_data_path()
        self._index_value: Optional[int] = None
        self._sentiment_level: Optional[SentimentLevel] = None
        self._load_index()
    
    def _get_data_path(self) -> Path:
        env_path = os.getenv("FEAR_GREED_DATA_PATH")
        if env_path:
            return Path(env_path)
        return self.DEFAULT_DATA_PATH
    
    def _load_index(self):
        if not self.data_path.exists():
            self._index_value = 50
            self._sentiment_level = SentimentLevel.NEUTRAL
            return
        
        try:
            with open(self.data_path, 'r') as f:
                data = json.load(f)
            
            if isinstance(data, dict):
                self._index_value = int(data.get('value', 50))
            elif isinstance(data, list) and len(data) > 0:
                latest = data[-1] if isinstance(data[-1], dict) else {'value': 50}
                self._index_value = int(latest.get('value', 50))
            else:
                self._index_value = 50
            
            self._index_value = max(0, min(100, self._index_value))
            self._sentiment_level = self._classify_sentiment(self._index_value)
        
        except (json.JSONDecodeError, ValueError, KeyError):
            self._index_value = 50
            self._sentiment_level = SentimentLevel.NEUTRAL
    
    def _classify_sentiment(self, value: int) -> SentimentLevel:
        for level, (low, high) in self.SENTIMENT_THRESHOLDS.items():
            if low <= value <= high:
                return level
        return SentimentLevel.NEUTRAL
    
    def get_index_value(self) -> int:
        return self._index_value or 50
    
    def get_sentiment_level(self) -> SentimentLevel:
        return self._sentiment_level or SentimentLevel.NEUTRAL
    
    def get_sentiment_name(self) -> str:
        level = self.get_sentiment_level()
        return level.name.replace('_', ' ').title()
    
    def get_risk_modifier(self) -> float:
        level = self.get_sentiment_level()
        return self.RISK_MODIFIERS.get(level, 1.0)
    
    def get_twap_modifiers(self) -> Tuple[int, float]:
        modifier = self.get_risk_modifier()
        base_intervals = 10
        base_delay_multiplier = 1.0
        
        if self._sentiment_level in (SentimentLevel.EXTREME_FEAR, SentimentLevel.EXTREME_GREED):
            adjusted_intervals = max(5, int(base_intervals * modifier))
            delay_multiplier = 1.5
        elif self._sentiment_level in (SentimentLevel.FEAR, SentimentLevel.GREED):
            adjusted_intervals = max(7, int(base_intervals * modifier))
            delay_multiplier = 1.2
        else:
            adjusted_intervals = base_intervals
            delay_multiplier = base_delay_multiplier
        
        return adjusted_intervals, delay_multiplier
    
    def get_grid_spacing_modifier(self) -> float:
        modifier = self.get_risk_modifier()
        
        if self._sentiment_level in (SentimentLevel.EXTREME_FEAR, SentimentLevel.EXTREME_GREED):
            return 1.3
        elif self._sentiment_level in (SentimentLevel.FEAR, SentimentLevel.GREED):
            return 1.15
        return 1.0

