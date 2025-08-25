"""
Batch Processing System for Complex Neurological Transformations
================================================================
Handles large SVG files by processing strokes in batches and combining results.
"""

import numpy as np
from typing import List, Tuple, Dict, Any
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import multiprocessing as mp
from functools import partial

from neurological_memory_engine import NeurologicalMemoryEngine
from entropy_memory_engine import ENTROPY_ENGINE

logger = logging.getLogger("neurological_batch")

class NeurologicalBatchProcessor:
    """
    Processes complex drawings with many strokes by:
    1. Dividing strokes into manageable batches
    2. Processing each batch in parallel
    3. Combining results intelligently
    """
    
    def __init__(self, batch_size: int = 20, max_workers: int = None):
        """
        Initialize batch processor
        
        Args:
            batch_size: Number of strokes to process per batch
            max_workers: Maximum parallel workers (None = CPU count)
        """
        self.batch_size = batch_size
        self.max_workers = max_workers or mp.cpu_count()
        self.engine = NeurologicalMemoryEngine()
        
    def _create_batches(self, strokes: List[List[Tuple[float, float]]]) -> List[List[List[Tuple[float, float]]]]:
        """Divide strokes into batches"""
        batches = []
        for i in range(0, len(strokes), self.batch_size):
            batch = strokes[i:i + self.batch_size]
            batches.append(batch)
        logger.info(f"Created {len(batches)} batches from {len(strokes)} strokes")
        return batches
    
    def _process_single_batch(
        self,
        batch: List[List[Tuple[float, float]]],
        batch_id: int,
        emotion: str,
        intensity: float,
        randomness: float,
        time_stages: List[float],
        use_entropy: bool
    ) -> Tuple[List[List[List[Tuple[float, float]]]], Dict]:
        """Process a single batch of strokes"""
        logger.info(f"Processing batch {batch_id} with {len(batch)} strokes")
        
        # Create a new engine instance for this batch (thread-safe)
        engine = NeurologicalMemoryEngine()
        
        # Encode memory
        encoded, encode_meta = engine.encode_memory(
            batch, emotion, intensity, randomness
        )
        
        # Process through time stages
        results = [encoded]  # Stage 0: immediate
        
        if use_entropy:
            # Apply entropy-based processing
            entropy_stages, entropy_meta = ENTROPY_ENGINE.generate_entropy_timeline(
                encoded, time_stages[1:], emotion  # Skip stage 0
            )
            
            # Blend with neurological recall
            for i, hours in enumerate(time_stages[1:]):
                engine.temporal.time_since_encoding = hours * 60
                
                recalled, recall_meta = engine.recall_memory(
                    encoded,
                    time_elapsed=hours,
                    recall_emotion=emotion,
                    intensity=intensity,
                    randomness=randomness
                )
                
                # Blend with entropy if available
                if i < len(entropy_stages):
                    entropy_weight = min(0.8, hours / 168.0)
                    neuro_weight = 1.0 - entropy_weight
                    
                    blended = []
                    for j in range(min(len(recalled), len(entropy_stages[i]))):
                        if j < len(recalled) and j < len(entropy_stages[i]):
                            # Weighted average of strokes
                            neuro_stroke = recalled[j]
                            entropy_stroke = entropy_stages[i][j]
                            
                            if neuro_stroke and entropy_stroke:
                                blend_len = min(len(neuro_stroke), len(entropy_stroke))
                                blended_stroke = []
                                for k in range(blend_len):
                                    x = neuro_stroke[k][0] * neuro_weight + entropy_stroke[k][0] * entropy_weight
                                    y = neuro_stroke[k][1] * neuro_weight + entropy_stroke[k][1] * entropy_weight
                                    blended_stroke.append((x, y))
                                blended.append(blended_stroke)
                            elif neuro_stroke:
                                blended.append(neuro_stroke)
                    
                    results.append(blended)
                else:
                    results.append(recalled)
        else:
            # Original neurological processing without entropy
            for hours in time_stages[1:]:
                engine.temporal.time_since_encoding = hours * 60
                
                recalled, recall_meta = engine.recall_memory(
                    encoded,
                    time_elapsed=hours,
                    recall_emotion=emotion,
                    intensity=intensity,
                    randomness=randomness
                )
                results.append(recalled)
        
        metadata = {
            'batch_id': batch_id,
            'strokes_processed': len(batch),
            'stages': len(results)
        }
        
        return results, metadata
    
    def process_complex_drawing(
        self,
        strokes: List[List[Tuple[float, float]]],
        emotion: str,
        intensity: float,
        randomness: float,
        time_stages: List[float] = [0, 6, 24, 168],
        use_entropy: bool = True,
        progress_callback: callable = None
    ) -> Tuple[List[List[List[Tuple[float, float]]]], Dict]:
        """
        Process a complex drawing with many strokes
        
        Args:
            strokes: List of strokes (polylines)
            emotion: Emotional state
            intensity: Emotion intensity (0-1)
            randomness: Randomness factor (0-1)
            time_stages: Time points in hours
            use_entropy: Whether to use entropy processing
            progress_callback: Optional callback for progress updates
            
        Returns:
            Tuple of (results per time stage, metadata)
        """
        logger.info(f"Starting batch processing for {len(strokes)} strokes")
        
        # Create batches
        batches = self._create_batches(strokes)
        
        # Initialize results structure
        combined_results = [[] for _ in time_stages]
        all_metadata = {
            'total_strokes': len(strokes),
            'batch_count': len(batches),
            'batch_size': self.batch_size,
            'batches': []
        }
        
        # Process batches in parallel but maintain order
        batch_results_dict = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all batch processing tasks
            future_to_batch = {}
            for batch_id, batch in enumerate(batches):
                future = executor.submit(
                    self._process_single_batch,
                    batch, batch_id, emotion, intensity, 
                    randomness, time_stages, use_entropy
                )
                future_to_batch[future] = batch_id
            
            # Collect results as they complete
            completed = 0
            for future in as_completed(future_to_batch):
                batch_id = future_to_batch[future]
                try:
                    batch_results, batch_meta = future.result()
                    
                    # Store results with batch_id to maintain order
                    batch_results_dict[batch_id] = batch_results
                    all_metadata['batches'].append(batch_meta)
                    
                    completed += 1
                    if progress_callback:
                        progress_callback(completed, len(batches))
                    
                    logger.info(f"Completed batch {batch_id} ({completed}/{len(batches)})")
                    
                except Exception as e:
                    logger.error(f"Batch {batch_id} failed: {str(e)}")
                    # Add empty results for failed batch
                    batch_results_dict[batch_id] = [[] for _ in time_stages]
        
        # Combine results in correct order
        for batch_id in sorted(batch_results_dict.keys()):
            batch_results = batch_results_dict[batch_id]
            for stage_idx, stage_strokes in enumerate(batch_results):
                combined_results[stage_idx].extend(stage_strokes)
        
        # Apply spatial coherence correction
        combined_results = self._apply_spatial_coherence(combined_results, emotion)
        
        # Calculate summary statistics
        all_metadata['stages_summary'] = []
        for stage_idx, stage in enumerate(combined_results):
            all_metadata['stages_summary'].append({
                'stage': stage_idx,
                'time_hours': time_stages[stage_idx] if stage_idx < len(time_stages) else 0,
                'strokes_remaining': len(stage),
                'retention_rate': len(stage) / max(1, len(strokes))
            })
        
        logger.info(f"Batch processing complete. Final stages: {[len(s) for s in combined_results]}")
        
        return combined_results, all_metadata
    
    def _apply_spatial_coherence(
        self,
        results: List[List[List[Tuple[float, float]]]],
        emotion: str
    ) -> List[List[List[Tuple[float, float]]]]:
        """
        Apply spatial coherence to maintain relationships between strokes
        that were processed in different batches
        """
        # For anxiety and confusion, add some global distortion
        if emotion in ['anxiety', 'confusion']:
            for stage_idx in range(1, len(results)):  # Skip immediate stage
                stage = results[stage_idx]
                
                # Add global jitter that increases with time
                jitter_amount = stage_idx * 0.5
                for stroke in stage:
                    for i, point in enumerate(stroke):
                        if isinstance(point, tuple) and len(point) == 2:
                            noise_x = np.random.normal(0, jitter_amount)
                            noise_y = np.random.normal(0, jitter_amount)
                            stroke[i] = (point[0] + noise_x, point[1] + noise_y)
        
        # For melancholy, apply global downward drift
        elif emotion == 'melancholy':
            for stage_idx in range(1, len(results)):
                stage = results[stage_idx]
                drift = stage_idx * 2.0  # Increasing drift over time
                
                for stroke in stage:
                    for i, point in enumerate(stroke):
                        if isinstance(point, tuple) and len(point) == 2:
                            stroke[i] = (point[0], point[1] + drift)
        
        return results


# Singleton instance
BATCH_PROCESSOR = NeurologicalBatchProcessor()


def process_with_batch_neurological_engine(
    strokes: List[List[Tuple[float, float]]],
    emotion: str,
    intensity: float,
    randomness: float,
    time_stages: List[float] = [0, 6, 24, 168],
    use_entropy: bool = True,
    batch_size: int = 20
) -> Tuple[List[List[List[Tuple[float, float]]]], Dict]:
    """
    Convenience function for batch processing complex drawings
    
    This is a drop-in replacement for process_with_neurological_engine
    that handles large drawings efficiently.
    """
    processor = NeurologicalBatchProcessor(batch_size=batch_size)
    
    return processor.process_complex_drawing(
        strokes=strokes,
        emotion=emotion,
        intensity=intensity,
        randomness=randomness,
        time_stages=time_stages,
        use_entropy=use_entropy
    )