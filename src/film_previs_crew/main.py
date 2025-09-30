"""
Main execution script for Film Pre-visualization Workflow.
Manages the feedback loop and iterative refinement process.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from dotenv import load_dotenv

from .crew import FilmPrevisCrew
from .utils.context_manager import ProjectContext
from .utils.validators import FeedbackValidator, StoryboardValidator, ValidationError


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/workflow.log', encoding='utf-8'),  # Added encoding
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class WorkflowManager:
    """Manages the complete pre-visualization workflow."""
    
    def __init__(self):
        """Initialize workflow manager."""
        load_dotenv()
        self.crew = FilmPrevisCrew()
        self.crew_instance = self.crew.create_crew()  # Add this
        self.context = ProjectContext(
            max_iterations=int(os.getenv('MAX_ITERATIONS', 5))
        )
        self.validator_feedback = FeedbackValidator()
        self.validator_storyboard = StoryboardValidator()
        
    def execute_initial_brief(self, creative_prompt: str) -> str:
        """Execute initial creative brief generation."""
        logger.info("="*80)
        logger.info("STAGE: Initial Creative Brief Generation")
        logger.info("="*80)
        
        result = self.crew_instance.kickoff(inputs={'prompt': creative_prompt})  # Changed
        
        brief = str(result)
        self.context.update_brief(brief)
        
        logger.info(f"Brief generated ({len(brief)} characters)")
        return brief
    
    def execute_storyboard_generation(self) -> Dict[str, Any]:
        """Execute storyboard generation."""
        logger.info("="*80)
        logger.info(f"STAGE: Storyboard Generation - Iteration {self.context.iteration_count + 1}")
        logger.info("="*80)
        
        # Build input with feedback history
        inputs = {'creative_brief': self.context.creative_brief}
        
        # Add feedback from previous iteration
        if self.context.feedback_history:
            last_feedback = self.context.feedback_history[-1]
            
            feedback_text = "REVISION REQUIRED based on previous iteration:\n\n"
            feedback_text += f"Creative Review (Score: {last_feedback.creative_review.get('creative_score')}/10):\n"
            
            for note in last_feedback.creative_review.get('revision_notes', []):
                feedback_text += f"- {note}\n"
            
            feedback_text += f"\nTechnical Review (Score: {last_feedback.technical_review.get('feasibility_score')}/10):\n"
            
            for constraint in last_feedback.technical_review.get('constraints_flagged', []):
                feedback_text += f"- {constraint}\n"
            
            for suggestion in last_feedback.technical_review.get('alternative_suggestions', []):
                feedback_text += f"- SUGGESTION: {suggestion}\n"
            
            inputs['feedback'] = feedback_text
            
            logger.info("Incorporating feedback:")
            logger.info(feedback_text[:200] + "...")
        
        result = self.crew_instance.kickoff(inputs=inputs)
        
        storyboard = self._parse_storyboard(str(result))
        self.context.update_storyboard(storyboard)
        
        logger.info(f"Storyboard generated with {len(storyboard.get('storyboard', []))} shots")
        return storyboard
    
    def execute_feedback_reviews(self) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Execute both reviews."""
        logger.info("="*80)
        logger.info("STAGE: Feedback Reviews")
        logger.info("="*80)
        
        creative_result = self.crew_instance.kickoff(  # Changed
            inputs={
                'creative_brief': self.context.creative_brief,
                'storyboard': json.dumps(self.context.current_storyboard, indent=2)
            }
        )
        
        technical_result = self.crew_instance.kickoff(  # Changed
            inputs={
                'creative_brief': self.context.creative_brief,
                'storyboard': json.dumps(self.context.current_storyboard, indent=2)
            }
        )
        
        creative_review = self._parse_review(str(creative_result), 'creative')
        technical_review = self._parse_review(str(technical_result), 'technical')
        
        try:
            self.validator_feedback.validate_creative_review(creative_review)
            self.validator_feedback.validate_technical_review(technical_review)
        except ValidationError as e:
            logger.warning(f"Review validation warning: {e}")
        
        logger.info(f"Creative Review - Score: {creative_review.get('creative_score')}/10, "
                   f"Approved: {creative_review.get('approved')}")
        logger.info(f"Technical Review - Score: {technical_review.get('feasibility_score')}/10, "
                   f"Approved: {technical_review.get('approved')}")
        
        self.context.add_feedback(creative_review, technical_review)
        
        return creative_review, technical_review
    
    def run_feedback_loop(self) -> bool:
        """
        Execute the iterative feedback loop.
        
        Returns:
            True if approved, False if max iterations reached
        """
        logger.info("\n" + "="*80)
        logger.info("STARTING FEEDBACK LOOP")
        logger.info("="*80 + "\n")
        
        while not self.context.has_reached_max_iterations():
            # Generate storyboard (or regenerate based on feedback)
            self.execute_storyboard_generation()
            
            # Get feedback from both reviewers
            creative_review, technical_review = self.execute_feedback_reviews()
            
            # Check approval criteria
            if self.context.check_approval(creative_review, technical_review):
                logger.info("\n" + "="*80)
                logger.info("✓ APPROVAL ACHIEVED")
                logger.info("="*80)
                logger.info(f"Final Creative Score: {creative_review.get('creative_score')}/10")
                logger.info(f"Final Technical Score: {technical_review.get('feasibility_score')}/10")
                logger.info(f"Total Iterations: {self.context.iteration_count}")
                return True
            
            # Log revision requirements
            logger.info(f"\n⟳ Revision Required - Iteration {self.context.iteration_count}/{self.context.max_iterations}")
            
            if creative_review.get('revision_notes'):
                logger.info("Creative Notes:")
                for note in creative_review.get('revision_notes', []):
                    logger.info(f"  • {note}")
            
            if technical_review.get('alternative_suggestions'):
                logger.info("Technical Suggestions:")
                for suggestion in technical_review.get('alternative_suggestions', []):
                    logger.info(f"  • {suggestion}")
        
        # Max iterations reached
        logger.warning("\n" + "="*80)
        logger.warning(" MAX ITERATIONS REACHED WITHOUT APPROVAL")
        logger.warning("="*80)
        logger.warning(f"Total Iterations: {self.context.iteration_count}")
        return False
    
    def save_outputs(self) -> Path:
        """
        Save all outputs to timestamped directory.
        
        Returns:
            Path to output directory
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path('outputs') / f'previs_{timestamp}'
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("\n" + "="*80)
        logger.info("SAVING OUTPUTS")
        logger.info("="*80)
        
        # Save creative brief
        brief_path = output_dir / 'creative_brief.md'
        with open(brief_path, 'w') as f:
            f.write(self.context.creative_brief)
        logger.info(f"✓ Saved: {brief_path}")
        
        # Save final storyboard
        storyboard_path = output_dir / 'storyboard_final.json'
        with open(storyboard_path, 'w') as f:
            json.dump(self.context.current_storyboard, f, indent=2)
        logger.info(f"✓ Saved: {storyboard_path}")
        
        # Save human-readable storyboard
        storyboard_md_path = output_dir / 'storyboard_final.md'
        self._save_storyboard_markdown(storyboard_md_path)
        logger.info(f"✓ Saved: {storyboard_md_path}")
        
        # Save iteration log
        iteration_log_path = output_dir / 'iteration_log.json'
        with open(iteration_log_path, 'w') as f:
            json.dump(self.context.export_summary(), f, indent=2)
        logger.info(f"✓ Saved: {iteration_log_path}")
        
        # Save feasibility report
        report_path = output_dir / 'feasibility_report.md'
        self._save_feasibility_report(report_path)
        logger.info(f"✓ Saved: {report_path}")
        
        logger.info(f"\n✓ All outputs saved to: {output_dir}")
        return output_dir
    
    def _parse_storyboard(self, result_text: str) -> Dict[str, Any]:
        """Parse storyboard from LLM result."""
        try:
            # Try to extract JSON from result
            start_idx = result_text.find('{')
            end_idx = result_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = result_text[start_idx:end_idx]
                storyboard = json.loads(json_str)
                
                # Validate structure
                if 'storyboard' in storyboard:
                    self.validator_storyboard.validate_storyboard(
                        storyboard.get('storyboard', [])
                    )
                    return storyboard
            
            # If no valid JSON, create from text description
            logger.warning("No valid JSON found, creating fallback storyboard")
            return self._create_fallback_storyboard(result_text)
                
        except Exception as e:
            logger.error(f"Failed to parse storyboard: {e}")
            return self._create_fallback_storyboard(result_text)

    def _create_fallback_storyboard(self, text: str) -> Dict[str, Any]:
        """Create basic storyboard from text description."""
        return {
            "storyboard": [
                {
                    "shot_number": "001",
                    "shot_type": "Wide Shot",
                    "framing_description": "Two people in cafe",
                    "action_description": "Characters talking",
                    "camera_movement": "Static",
                    "duration_seconds": 5,
                    "visual_notes": "Natural lighting"
                },
                {
                    "shot_number": "002",
                    "shot_type": "Close-up",
                    "framing_description": "Character face",
                    "action_description": "Reaction shot",
                    "camera_movement": "Static",
                    "duration_seconds": 3,
                    "visual_notes": "Soft focus"
                }
            ],
            "metadata": {
                "total_shots": 2,
                "raw_output": text[:200]
            }
        }
    
    def _parse_review(self, result_text: str, review_type: str) -> Dict[str, Any]:
        """Parse review feedback from LLM result."""
        try:
            # Try to extract JSON from result
            start_idx = result_text.find('{')
            end_idx = result_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = result_text[start_idx:end_idx]
                review = json.loads(json_str)
                return review
            else:
                raise ValueError("No JSON found in result")
                
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Failed to parse {review_type} review: {e}")
            # Return fallback structure
            if review_type == 'creative':
                return {
                    "creative_score": 5,
                    "approved": False,
                    "strengths": [],
                    "revision_notes": [f"Parse error: {str(e)}"]
                }
            else:
                return {
                    "feasibility_score": 5,
                    "approved": False,
                    "constraints_flagged": [f"Parse error: {str(e)}"],
                    "alternative_suggestions": []
                }
    
    def _save_storyboard_markdown(self, filepath: Path) -> None:
        """Save storyboard in human-readable markdown format."""
        if not self.context.current_storyboard:
            return
        
        shots = self.context.current_storyboard.get('storyboard', [])
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("# Storyboard - Final Version\n\n")
            f.write(f"**Total Shots:** {len(shots)}\n\n")
            f.write("---\n\n")
            
            for shot in shots:
                f.write(f"## Shot {shot.get('shot_number', 'N/A')}\n\n")
                f.write(f"**Type:** {shot.get('shot_type', 'N/A')}\n\n")
                f.write(f"**Framing:** {shot.get('framing_description', 'N/A')}\n\n")
                f.write(f"**Action:** {shot.get('action_description', 'N/A')}\n\n")
                f.write(f"**Camera Movement:** {shot.get('camera_movement', 'N/A')}\n\n")
                f.write(f"**Duration:** {shot.get('duration_seconds', 0)} seconds\n\n")
                f.write(f"**Visual Notes:** {shot.get('visual_notes', 'N/A')}\n\n")
                f.write("---\n\n")
    
    def _save_feasibility_report(self, filepath: Path) -> None:
        """Generate and save feasibility report."""
        if not self.context.feedback_history:
            return
        
        final_feedback = self.context.feedback_history[-1]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("# Technical Feasibility Report\n\n")
            f.write(f"**Project Status:** {'Approved' if self.context.is_approved else 'Not Approved'}\n")
            f.write(f"**Total Iterations:** {self.context.iteration_count}\n")
            f.write(f"**Final Feasibility Score:** {final_feedback.technical_review.get('feasibility_score')}/10\n\n")
            
            f.write("## Technical Constraints\n\n")
            constraints = final_feedback.technical_review.get('constraints_flagged', [])
            if constraints:
                for constraint in constraints:
                    f.write(f"- {constraint}\n")
            else:
                f.write("*No major constraints flagged.*\n")
            
            f.write("\n## Alternative Suggestions\n\n")
            alternatives = final_feedback.technical_review.get('alternative_suggestions', [])
            if alternatives:
                for alt in alternatives:
                    f.write(f"- {alt}\n")
            else:
                f.write("*No alternatives required.*\n")
            
            f.write("\n## Iteration Summary\n\n")
            f.write("| Iteration | Creative Score | Technical Score | Status |\n")
            f.write("|-----------|----------------|-----------------|--------|\n")
            
            for record in self.context.feedback_history:
                creative_score = record.creative_review.get('creative_score', 'N/A')
                technical_score = record.technical_review.get('feasibility_score', 'N/A')
                c_approved = record.creative_review.get('approved', False)
                t_approved = record.technical_review.get('approved', False)
                status = 'Approved' if (c_approved and t_approved) else 'Revisions'
                
                f.write(f"| {record.iteration} | {creative_score}/10 | {technical_score}/10 | {status} |\n")


def main():
    """Main entry point for the workflow."""
    
    # #  prompt for fast iterations 
    # CREATIVE_PROMPT = """
    # Simple 2-shot dialogue scene. Two people talking in a cafe. Natural lighting.
    # """
    CREATIVE_PROMPT = """
    Create a tense interrogation scene in a noir style. 
    
    Setting: A dimly lit police interrogation room with a single overhead light.
    
    Characters:
    - Detective Sarah Chen (40s, composed, methodical)
    - Marcus Rivera (30s, nervous, hiding something)
    
    Scene Goal: The detective must extract a confession through psychological pressure.
    The scene should build tension gradually through close-ups and strategic use of 
    silence. The lighting should create strong contrasts, with shadows playing across 
    faces. The pacing should be deliberate, allowing moments to breathe.
    
    Visual Style: Classic film noir - high contrast lighting, dutch angles for 
    moments of psychological pressure, use of negative space to create unease.
    
    Emotional Arc: Start with false confidence, transition through uncertainty, 
    end with psychological breakdown.
    """
    
    try:
        logger.info("\n" + "="*80)
        logger.info("FILM PRE-VISUALIZATION WORKFLOW - STAGE 1")
        logger.info("="*80 + "\n")
        
        # Initialize workflow
        manager = WorkflowManager()
        
        # Execute initial brief
        manager.execute_initial_brief(CREATIVE_PROMPT)
        
        # Run feedback loop
        success = manager.run_feedback_loop()
        
        # Save outputs
        output_dir = manager.save_outputs()
        
        # Final summary
        logger.info("\n" + "="*80)
        logger.info("WORKFLOW COMPLETE")
        logger.info("="*80)
        logger.info(f"Status: {'SUCCESS' if success else 'MAX ITERATIONS REACHED'}")
        logger.info(f"Output Directory: {output_dir}")
        logger.info(f"Total Iterations: {manager.context.iteration_count}")
        logger.info("="*80 + "\n")
        
        return 0 if success else 1
        
    except KeyboardInterrupt:
        logger.warning("\n Workflow interrupted by user")
        return 130
        
    except Exception as e:
        logger.error(f"\n✗ Fatal error: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())