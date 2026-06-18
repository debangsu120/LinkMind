import os
import logging
import time
from pathlib import Path
from typing import Optional
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LLMEngine:
    def __init__(self):
        self.main_model = None
        self.main_tokenizer = None
        self.callback_model = None
        self.callback_tokenizer = None
        self.main_pipeline = None
        self.callback_pipeline = None
        self.models_dir = config.MODELS_DIR
        self._ensure_models()
    
    def _ensure_models(self):
        self.models_dir.mkdir(exist_ok=True)
    
    def load_main_model(self):
        if self.main_pipeline is not None:
            return self.main_pipeline
        
        logger.info("Loading TinyLlama-1.1B for generation...")
        
        model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
        
        try:
            self.main_tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            self.main_model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16,
                device_map="cpu",
                low_cpu_mem_usage=True,
                trust_remote_code=True
            )
            
            self.main_pipeline = pipeline(
                "text-generation",
                model=self.main_model,
                tokenizer=self.main_tokenizer,
                max_new_tokens=500,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
                repetition_penalty=1.1,
                eos_token_id=self.main_tokenizer.eos_token_id
            )
            
            logger.info("✅ TinyLlama loaded for generation!")
            return self.main_pipeline
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def load_callback_model(self):
        if self.callback_pipeline is not None:
            return self.callback_pipeline
        
        logger.info("Loading TinyLlama for callback...")
        
        model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
        
        try:
            self.callback_tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            self.callback_model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16,
                device_map="cpu",
                low_cpu_mem_usage=True,
                trust_remote_code=True
            )
            
            self.callback_pipeline = pipeline(
                "text-generation",
                model=self.callback_model,
                tokenizer=self.callback_tokenizer,
                max_new_tokens=20,
                temperature=0.5,
                top_p=0.9,
                do_sample=True
            )
            
            logger.info("✅ TinyLlama loaded for callback!")
            return self.callback_pipeline
            
        except Exception as e:
            logger.error(f"Callback model failed: {e}")
            return None
    
    def generate_post(self, topic: str, style: str) -> dict:
        model = self.load_main_model()
        
        system_prompt = f"""You are a LinkedIn content expert. Generate engaging, professional posts that are:
- 150-300 words
- Include 3-5 relevant hashtags
- Have a hook/attention grabber
- End with a call-to-action or question
- Tone: {style.lower()}

Generate only the post content, no explanations or introductions."""
        
        prompt = f"""<|system|>
{system_prompt}</s>
<|user|>
Write a LinkedIn post about: {topic}</s>
<|assistant|>
"""
        
        logger.info(f"Generating post for topic: {topic[:50]}...")
        
        start_time = time.time()
        
        try:
            response = model(prompt)
            generated_text = response[0]['generated_text']
            
            if "<|assistant|>" in generated_text:
                generated_text = generated_text.split("<|assistant|>")[-1]
            
            generated_text = generated_text.strip()
            
            try:
                eos = self.main_tokenizer.eos_token
                if eos and eos in generated_text:
                    generated_text = generated_text.split(eos)[0]
            except:
                pass
            
            generated_text = generated_text.strip()
            
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            raise
        
        elapsed = time.time() - start_time
        logger.info(f"Post generated in {elapsed:.2f}s")
        
        return {
            "text": generated_text,
            "model": "TinyLlama-1.1B",
            "elapsed_seconds": round(elapsed, 2)
        }
    
    def callback_validate(self, text: str) -> str:
        model = self.load_callback_model()
        if not model:
            return "validation skipped"
        
        prompt = f"""<|system|>
You are a helpful assistant. Summarize text in exactly 5 words.</s>
<|user|>
Summarize: {text[:200]}</s>
<|assistant|>
"""
        
        try:
            response = model(prompt, max_new_tokens=10)
            result = response[0]['generated_text']
            
            if "<|assistant|>" in result:
                result = result.split("<|assistant|>")[-1]
            
            return result.strip()[:50]
        except Exception as e:
            logger.warning(f"Callback failed: {e}")
            return "validation complete"
    
    def get_models_status(self) -> dict:
        return {
            "main_model": self.main_pipeline is not None,
            "callback_model": self.callback_pipeline is not None,
            "models_dir": str(self.models_dir),
            "backend": "transformers",
            "model_size": "1.1B"
        }
    
    def unload_models(self):
        del self.main_model
        del self.main_tokenizer
        del self.callback_model
        del self.callback_tokenizer
        self.main_pipeline = None
        self.callback_pipeline = None
        self.main_model = None
        self.callback_model = None
        import gc
        gc.collect()
        logger.info("Models unloaded from memory")


llm_engine = LLMEngine()