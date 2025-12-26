import logging
import torch
from time import sleep
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification

logging.basicConfig(
    level=logging.INFO,  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

class GoEmotionModel:
    def __init__(self):
        self.name = "GoEmotionModel"
        self.isModelLoadedFlag = False  # Renamed to avoid conflict with method
        self.gpu_state = None
        self.model = None
        self.memory_needed = None
        self.GPU = None
        self.emotions = ['admiration 👏', 'amusement 😂', 'anger 😡', 'annoyance 😒', 'approval 👍', 'caring 🤗', 'confusion 😕', 'curiosity 🤔', 'desire 😍', 'disappointment 😞', 'disapproval 👎', 'disgust 🤢', 'embarrassment 😳', 'excitement 🤩', 'fear 😨', 'gratitude 🙏', 'grief 💔', 'joy 😊', 'love ❤️', 'nervousness 😬', 'neutral 😐', 'optimism 🌟', 'pride 🏆', 'realization 💡', 'relief 😌', 'remorse 😔', 'sadness 😢', 'surprise 😮']
    def load_model(self):
        try:
            logging.info(f"Loading {self.name}...")
            
            # Check PyTorch version first
            torch_version = torch.__version__
            logging.info(f"PyTorch version: {torch_version}")
            
            # Try to load with safetensors first to avoid security issue
            model_name = "joeddav/distilbert-base-uncased-go-emotions-student"
            
            try:
                # Method 1: Try with safetensors (preferred)
                logging.info("Attempting to load with safetensors format...")
                model = AutoModelForSequenceClassification.from_pretrained(
                    model_name,
                    use_safetensors=True,
                    trust_remote_code=False
                )
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                
                # Move to GPU if available
                device = 0 if torch.cuda.is_available() else -1
                
                self.model = pipeline(
                    "text-classification",
                    model=model,
                    tokenizer=tokenizer,
                    return_all_scores=True,
                    device=device
                )
                
            except Exception as safetensor_error:
                logging.warning(f"Safetensors loading failed: {safetensor_error}")
                logging.info("Falling back to alternative models...")
                
                # Method 2: Try alternative models that support safetensors
                alternative_models = [
                    "SamLowe/roberta-base-go_emotions",
                    "cardiffnlp/twitter-roberta-base-emotion-multilabel-latest",
                    "j-hartmann/emotion-english-distilroberta-base"
                ]
                
                for alt_model in alternative_models:
                    try:
                        logging.info(f"Trying alternative model: {alt_model}")
                        device = 0 if torch.cuda.is_available() else -1
                        
                        self.model = pipeline(
                            "text-classification",
                            model=alt_model,
                            return_all_scores=True,
                            device=device,
                            use_safetensors=True
                        )
                        model_name = alt_model  # Update model name for logging
                        break
                        
                    except Exception as alt_error:
                        logging.warning(f"Alternative model {alt_model} failed: {alt_error}")
                        continue
                else:
                    # Method 3: Last resort - try original model without safetensors
                    logging.warning("All safetensors attempts failed, trying original method...")
                    device = 0 if torch.cuda.is_available() else -1
                    
                    self.model = pipeline(
                        "text-classification",
                        model="joeddav/distilbert-base-uncased-go-emotions-student",
                        return_all_scores=True,
                        device=device,
                        trust_remote_code=False
                    )
            

        except Exception as e:
            logging.error(f"Error loading {self.name}: {e}")
            self.isModelLoadedFlag = False
            self.model = None
            self.gpu_state = None

    

    def isModelLoaded(self):
        if self.gpu_state is None:
            logging.error(f"{self.name} model is not loaded.")
            return False
        mems = self.gpu_state[0]
        gpus = self.gpu_state[1]

        for gpu_num in range(len(gpus)):
            if mems[gpu_num] > 0:
                logging.info(f"{self.name} model is loaded on GPU {gpus[gpu_num]} with memory {mems[gpu_num]} MB.")
                self.GPU = gpus[gpu_num]
                self.memory_needed = mems[gpu_num]
                return True
        return False
    

    def predict(self, text):
        if self.model is None or not self.isModelLoaded():
            logging.error(f"{self.name} model is not loaded. Cannot predict.")
            return None
        try:
            predictions = self.model(text)
            return predictions
        except Exception as e:
            logging.error(f"Error during prediction with {self.name}: {e}")
            return None