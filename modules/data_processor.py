"""
Data processing module for medical datasets
Handles downloading, cleaning, and chunking of medical data
"""
import os
import json
import pandas as pd
from pathlib import Path
from typing import List, Dict
import re
from kaggle.api.kaggle_api_extended import KaggleApi
import requests
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import RAW_DATA_DIR, PROCESSED_DATA_DIR


class DataProcessor:
    """Process medical datasets for knowledge base"""
    
    def __init__(self):
        self.raw_dir = RAW_DATA_DIR
        self.processed_dir = PROCESSED_DATA_DIR
        self.setup_kaggle()
    
    def setup_kaggle(self):
        """Setup Kaggle API credentials"""
        kaggle_dir = Path.home() / ".kaggle"
        kaggle_dir.mkdir(exist_ok=True)
        
        kaggle_json = kaggle_dir / "kaggle.json"
        if not kaggle_json.exists():
            # Copy from project root
            project_kaggle = Path(__file__).parent.parent.parent / "kaggle.json"
            if project_kaggle.exists():
                import shutil
                import os
                shutil.copy(project_kaggle, kaggle_json)
                # Set permissions (Unix only)
                if os.name != 'nt':  # Not Windows
                    kaggle_json.chmod(0o600)
        
        self.kaggle_api = KaggleApi()
        self.kaggle_api.authenticate()
    
    def download_kaggle_dataset(self, dataset_name: str, unzip: bool = True):
        """Download dataset from Kaggle"""
        try:
            print(f"Downloading {dataset_name} from Kaggle...")
            self.kaggle_api.dataset_download_files(
                dataset_name, 
                path=str(self.raw_dir), 
                unzip=unzip
            )
            print(f"✓ Downloaded {dataset_name}")
            return True
        except Exception as e:
            print(f"✗ Error downloading {dataset_name}: {e}")
            return False
    
    def download_medical_datasets(self):
        """Download multiple medical datasets"""
        datasets = [
            "tushar268/medical-qa-dataset",  # Medical Q&A
            "nikhilpandey360/medical-questions-and-answers",  # Medical Q&A
            "suraj520/medical-symptoms-dataset",  # Symptoms
            "prasad22/healthcare-dataset",  # Healthcare data
        ]
        
        downloaded = []
        for dataset in datasets:
            if self.download_kaggle_dataset(dataset):
                downloaded.append(dataset)
        
        # Also download from other sources
        self.download_additional_sources()
        
        return downloaded
    
    def download_additional_sources(self):
        """Download medical data from other sources"""
        # Create fallback medical knowledge if no datasets available
        self._create_fallback_medical_data()
    
    def _create_fallback_medical_data(self):
        """Create comprehensive fallback medical knowledge base"""
        fallback_file = self.raw_dir / "fallback_medical_knowledge.json"
        
        if fallback_file.exists():
            return
        
        medical_knowledge = [
            {
                "text": "A headache is a pain in the head or upper neck. Common causes include tension, migraines, sinus infections, dehydration, and eye strain. For mild headaches, rest, hydration, and over-the-counter pain relievers like ibuprofen or acetaminophen can help. If headaches are severe, frequent, or accompanied by other symptoms like fever or vision changes, consult a healthcare provider."
            },
            {
                "text": "Fever is a temporary increase in body temperature, usually a sign that your body is fighting an infection. Normal body temperature is around 98.6°F (37°C). A fever is typically considered to be 100.4°F (38°C) or higher. Treatment includes rest, staying hydrated, and taking fever-reducing medications like acetaminophen or ibuprofen. Seek medical attention if fever is very high (above 103°F), lasts more than 3 days, or is accompanied by severe symptoms."
            },
            {
                "text": "Coughing is a reflex action to clear your airways of mucus and irritants. Common causes include colds, flu, allergies, asthma, and smoking. For dry coughs, stay hydrated and use cough drops. For productive coughs, expectorants can help. If a cough persists for more than 3 weeks, is severe, produces blood, or is accompanied by chest pain or difficulty breathing, see a doctor."
            },
            {
                "text": "Nausea is an uneasy feeling in the stomach that may lead to vomiting. Common causes include motion sickness, food poisoning, pregnancy, medications, and infections. Treatment includes staying hydrated with small sips of water, eating bland foods, avoiding strong odors, and getting fresh air. Anti-nausea medications may help. Seek medical care if nausea is severe, persistent, or accompanied by severe abdominal pain."
            },
            {
                "text": "Chest pain can have many causes, from muscle strain to serious heart conditions. If you experience sudden, severe chest pain, especially with shortness of breath, sweating, or pain radiating to the arm or jaw, seek emergency medical care immediately as it could be a heart attack. For mild chest pain, it may be due to indigestion, muscle strain, or anxiety. Always consult a healthcare provider for persistent or concerning chest pain."
            },
            {
                "text": "Abdominal pain can range from mild discomfort to severe pain. Common causes include indigestion, gas, constipation, food poisoning, and menstrual cramps. For mild pain, rest, hydration, and avoiding trigger foods can help. Seek immediate medical attention if pain is severe, sudden, persistent, or accompanied by fever, vomiting, or difficulty breathing."
            },
            {
                "text": "A sore throat is pain, scratchiness, or irritation of the throat that often worsens when swallowing. Common causes include viral infections (colds, flu), bacterial infections (strep throat), allergies, and dry air. Treatment includes rest, warm salt water gargles, staying hydrated, and over-the-counter pain relievers. See a doctor if symptoms persist more than a week, are severe, or include difficulty breathing or swallowing."
            },
            {
                "text": "Fatigue is a feeling of tiredness or lack of energy. It can be caused by lack of sleep, stress, poor nutrition, medical conditions, or medications. To combat fatigue, ensure adequate sleep (7-9 hours), maintain a balanced diet, stay hydrated, exercise regularly, and manage stress. If fatigue is persistent, severe, or interferes with daily life, consult a healthcare provider as it may indicate an underlying medical condition."
            },
            {
                "text": "Dizziness is a feeling of being lightheaded, unsteady, or having a spinning sensation (vertigo). Common causes include inner ear problems, low blood pressure, dehydration, medications, and anxiety. For mild dizziness, sit or lie down, stay hydrated, and avoid sudden movements. Seek medical attention if dizziness is severe, persistent, or accompanied by chest pain, difficulty speaking, or loss of consciousness."
            },
            {
                "text": "First aid for cuts and wounds: 1) Stop bleeding by applying direct pressure with a clean cloth, 2) Clean the wound with running water, 3) Apply an antibiotic ointment, 4) Cover with a sterile bandage, 5) Change the bandage daily. Seek medical care if the wound is deep, won't stop bleeding, shows signs of infection (redness, swelling, pus), or if you haven't had a tetanus shot in the last 10 years."
            },
            {
                "text": "Burns are classified by severity: First-degree (superficial, red skin), second-degree (blisters, more pain), and third-degree (deep, may appear white or charred). For minor burns, cool the area with cool (not cold) water for 10-15 minutes, cover with a sterile bandage, and take pain relievers. Seek emergency care for severe burns, burns on face/hands/feet/genitals, chemical or electrical burns, or if the person shows signs of shock."
            },
            {
                "text": "CPR (Cardiopulmonary Resuscitation) steps: 1) Check for responsiveness and call emergency services, 2) Open the airway by tilting the head back, 3) Check for breathing, 4) If not breathing, start chest compressions: place hands on center of chest, compress 2 inches deep at 100-120 compressions per minute, 5) After 30 compressions, give 2 rescue breaths if trained. Continue until help arrives or the person starts breathing. Hands-only CPR (compressions only) is also effective."
            },
            {
                "text": "Choking first aid: For adults and children over 1 year, use the Heimlich maneuver: Stand behind the person, place hands above the navel, make a fist with one hand, grasp with the other, and give quick upward thrusts. For infants under 1 year, alternate 5 back blows and 5 chest thrusts. If the person becomes unconscious, start CPR. Always call emergency services for choking incidents."
            },
            {
                "text": "High blood pressure (hypertension) is a condition where the force of blood against artery walls is too high. Normal blood pressure is below 120/80 mmHg. Risk factors include age, family history, obesity, lack of exercise, smoking, and high salt intake. Management includes lifestyle changes (diet, exercise, weight loss, reducing salt), and medications if needed. Regular monitoring and medical follow-up are important."
            },
            {
                "text": "Diabetes is a condition where the body cannot properly use or produce insulin, leading to high blood sugar. Type 1 diabetes requires insulin injections. Type 2 diabetes can often be managed with diet, exercise, and medications. Symptoms include increased thirst, frequent urination, fatigue, and blurred vision. Management includes monitoring blood sugar, following a diabetic diet, regular exercise, and taking medications as prescribed. Regular medical check-ups are essential."
            },
            {
                "text": "Asthma is a chronic condition that causes inflammation and narrowing of airways, leading to wheezing, coughing, chest tightness, and shortness of breath. Triggers include allergens, exercise, cold air, and respiratory infections. Treatment includes avoiding triggers, using rescue inhalers for acute attacks, and controller medications for long-term management. Have an asthma action plan and seek emergency care for severe attacks that don't respond to medication."
            },
            {
                "text": "Allergic reactions can range from mild (itching, hives) to severe (anaphylaxis). Mild reactions can be treated with antihistamines and avoiding the allergen. Severe allergic reactions (anaphylaxis) are medical emergencies characterized by difficulty breathing, swelling of face/throat, rapid pulse, and dizziness. Use an epinephrine auto-injector if available and call emergency services immediately. People with known severe allergies should carry epinephrine and wear medical identification."
            },
            {
                "text": "Common cold symptoms include runny nose, sneezing, sore throat, cough, and mild fever. Treatment focuses on symptom relief: rest, stay hydrated, use saline nasal sprays, take over-the-counter cold medications, and use a humidifier. Most colds resolve in 7-10 days. See a doctor if symptoms are severe, last more than 10 days, or include high fever or difficulty breathing."
            },
            {
                "text": "Influenza (flu) symptoms include fever, chills, body aches, fatigue, cough, and sore throat. Treatment includes rest, staying hydrated, taking antiviral medications if started early (within 48 hours), and over-the-counter symptom relievers. The flu vaccine is the best prevention. Seek medical care if symptoms are severe, you're at high risk for complications, or symptoms worsen after initial improvement."
            },
            {
                "text": "Food poisoning symptoms include nausea, vomiting, diarrhea, abdominal cramps, and sometimes fever. Treatment includes staying hydrated with water and electrolyte solutions, eating bland foods when able, and resting. Most cases resolve in 1-3 days. Seek medical care if symptoms are severe, persistent (more than 3 days), include signs of dehydration (dry mouth, decreased urination, dizziness), or if you suspect botulism or other serious foodborne illness."
            }
        ]
        
        with open(fallback_file, "w", encoding="utf-8") as f:
            json.dump(medical_knowledge, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Created fallback medical knowledge base with {len(medical_knowledge)} entries")
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if pd.isna(text) or not text:
            return ""
        
        text = str(text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\'"]', '', text)
        text = text.strip()
        return text
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks"""
        import sys
        sys.path.append(str(Path(__file__).parent.parent))
        from config import CHUNK_SIZE, CHUNK_OVERLAP
        
        chunk_size = chunk_size or CHUNK_SIZE
        overlap = overlap or CHUNK_OVERLAP
        
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        words = text.split()
        current_chunk = []
        current_length = 0
        
        for word in words:
            word_length = len(word) + 1  # +1 for space
            if current_length + word_length > chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                # Start new chunk with overlap
                overlap_words = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                current_chunk = overlap_words + [word]
                current_length = sum(len(w) + 1 for w in current_chunk)
            else:
                current_chunk.append(word)
                current_length += word_length
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
    
    def process_csv_files(self) -> List[Dict]:
        """Process CSV files from raw data"""
        documents = []
        
        for csv_file in self.raw_dir.glob("*.csv"):
            try:
                df = pd.read_csv(csv_file)
                print(f"Processing {csv_file.name}...")
                
                # Common column patterns
                question_cols = [col for col in df.columns if 'question' in col.lower() or 'query' in col.lower()]
                answer_cols = [col for col in df.columns if 'answer' in col.lower() or 'response' in col.lower()]
                text_cols = [col for col in df.columns if 'text' in col.lower() or 'content' in col.lower()]
                medical_cols = [col for col in df.columns if any(term in col.lower() for term in ['medical', 'condition', 'symptom', 'medication', 'treatment', 'diagnosis'])]
                
                for _, row in df.iterrows():
                    # Try to extract Q&A pairs
                    if question_cols and answer_cols:
                        question = self.clean_text(row[question_cols[0]])
                        answer = self.clean_text(row[answer_cols[0]])
                        if question and answer:
                            combined = f"Question: {question}\nAnswer: {answer}"
                            documents.append({
                                "text": combined,
                                "source": csv_file.name,
                                "type": "qa"
                            })
                    # Or just text content
                    elif text_cols:
                        text = self.clean_text(row[text_cols[0]])
                        if text:
                            chunks = self.chunk_text(text)
                            for chunk in chunks:
                                documents.append({
                                    "text": chunk,
                                    "source": csv_file.name,
                                    "type": "text"
                                })
                    # Handle medical data (conditions, medications, etc.)
                    elif medical_cols:
                        medical_info_parts = []
                        for col in df.columns:
                            val = row[col]
                            if pd.notna(val) and str(val).strip():
                                medical_info_parts.append(f"{col}: {self.clean_text(str(val))}")
                        
                        if medical_info_parts:
                            combined_text = ". ".join(medical_info_parts)
                            chunks = self.chunk_text(combined_text)
                            for chunk in chunks:
                                documents.append({
                                    "text": chunk,
                                    "source": csv_file.name,
                                    "type": "medical_data"
                                })
            except Exception as e:
                print(f"Error processing {csv_file.name}: {e}")
                import traceback
                traceback.print_exc()
        
        return documents
    
    def process_json_files(self) -> List[Dict]:
        """Process JSON files from raw data"""
        documents = []
        
        for json_file in self.raw_dir.glob("*.json"):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                print(f"Processing {json_file.name}...")
                
                # Handle different JSON structures
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict):
                            # Try multiple field names
                            text = (item.get("text") or item.get("content") or 
                                   item.get("answer") or item.get("response") or
                                   item.get("question") + " " + item.get("answer", "") if item.get("question") else None)
                            if text:
                                text = self.clean_text(text)
                                if text and len(text) > 20:  # Minimum length
                                    documents.append({
                                        "text": text,
                                        "source": json_file.name,
                                        "type": "json"
                                    })
                        elif isinstance(item, str) and len(item) > 50:
                            text = self.clean_text(item)
                            if text:
                                chunks = self.chunk_text(text)
                                for chunk in chunks:
                                    documents.append({
                                        "text": chunk,
                                        "source": json_file.name,
                                        "type": "json"
                                    })
                elif isinstance(data, dict):
                    # Extract all text values
                    for key, value in data.items():
                        if isinstance(value, str) and len(value) > 50:
                            text = self.clean_text(value)
                            if text:
                                chunks = self.chunk_text(text)
                                for chunk in chunks:
                                    documents.append({
                                        "text": chunk,
                                        "source": json_file.name,
                                        "type": "json"
                                    })
                        elif isinstance(value, (list, dict)):
                            # Recursively process nested structures
                            nested_docs = self._process_nested_json(value, json_file.name)
                            documents.extend(nested_docs)
            except Exception as e:
                print(f"Error processing {json_file.name}: {e}")
        
        return documents
    
    def _process_nested_json(self, data, source_name: str) -> List[Dict]:
        """Recursively process nested JSON structures"""
        documents = []
        if isinstance(data, list):
            for item in data:
                documents.extend(self._process_nested_json(item, source_name))
        elif isinstance(data, dict):
            text = data.get("text") or data.get("content") or data.get("answer")
            if text and isinstance(text, str) and len(text) > 20:
                text = self.clean_text(text)
                if text:
                    documents.append({
                        "text": text,
                        "source": source_name,
                        "type": "json"
                    })
            else:
                for value in data.values():
                    documents.extend(self._process_nested_json(value, source_name))
        return documents
    
    def process_all_data(self) -> List[Dict]:
        """Process all raw data files"""
        print("Processing all data files...")
        documents = []
        
        documents.extend(self.process_csv_files())
        documents.extend(self.process_json_files())
        
        # Save processed documents
        processed_file = self.processed_dir / "processed_documents.json"
        with open(processed_file, "w", encoding="utf-8") as f:
            json.dump(documents, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Processed {len(documents)} documents")
        return documents

