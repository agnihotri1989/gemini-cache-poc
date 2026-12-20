
from pydantic import BaseModel





  

class CacheResult(BaseModel):
    label: str
    answer: str
    latency_sec: float
    prompt_tokens: int
    cached_tokens: int

    # property lagane ise hum result.cache_hit_percent  iske bajaye result.cache_hit_percent()  
    @property
    def cache_hit_percent(self) -> float:
        if self.prompt_tokens == 0:
            return 0.0
        return round((self.cached_tokens / self.prompt_tokens) * 100, 1)



def callfn():
    cachresult = CacheResult()
    cachresult.cache_hit_percent
   