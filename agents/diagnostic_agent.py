from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import json

class DiagnosticAgent:
    def __init__(self, api_key=None):
        try:
            self.llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.3,
                api_key=api_key or "sk-your-free-api-key"
            )
            self.setup_chains()
        except Exception as e:
            print(f"Warning: Could not initialize LLM. Using mock responses. Error: {e}")
            self.llm = None
    
    def setup_chains(self):
        # Comprehensive diagnostic prompt with document type context
        diagnostic_prompt = PromptTemplate(
            input_variables=["clinical_case", "clinical_notes", "lab_data", "image_findings", "documents", "document_types"],
            template="""
            You are a highly experienced diagnostic physician. Analyze the following patient information:

            CLINICAL CASE DESCRIPTION:
            {clinical_case}

            CLINICAL MESSAGES/NOTES:
            {clinical_notes}

            LAB RESULTS/EXCEL DATA:
            {lab_data}

            MEDICAL IMAGE FINDINGS:
            {image_findings}

            DOCUMENTS ANALYSIS:
            {documents}

            DOCUMENT TYPES:
            {document_types}

            Please provide a comprehensive diagnostic analysis including:

            1. PRIMARY DIAGNOSIS: Most likely diagnosis based on evidence
            2. DIFFERENTIAL DIAGNOSES: Other possible conditions to consider
            3. KEY FINDINGS: Highlight most significant clinical, lab, and imaging findings
            4. RECOMMENDED TESTS: Additional tests needed for confirmation
            5. TREATMENT PLAN: Immediate and long-term management recommendations
            6. FOLLOW-UP: When and what type of follow-up is needed
            7. URGENCY LEVEL: Is this an emergency? (High/Medium/Low)

            Format your response clearly with headings and bullet points.
            """
        )
        
        # Report generation prompt
        report_prompt = PromptTemplate(
            input_variables=["diagnosis", "patient_info"],
            template="""
            Generate a professional medical report based on the diagnosis:

            Diagnosis: {diagnosis}
            Patient Info: {patient_info}

            Create a structured report with sections:
            - Patient Information Summary
            - Clinical Findings
            - Laboratory Results Interpretation
            - Imaging Findings Analysis
            - Final Diagnosis
            - Treatment Recommendations
            - Follow-up Plan
            - Urgency Assessment

            Use professional medical terminology and format.
            """
        )
        
        if self.llm:
            self.diagnostic_chain = LLMChain(llm=self.llm, prompt=diagnostic_prompt)
            self.report_chain = LLMChain(llm=self.llm, prompt=report_prompt)
    
    def analyze_case(self, clinical_case, clinical_notes, lab_data, image_findings, documents, document_types=""):
        """Analyze complete patient case"""
        try:
            if self.llm is None:
                # Return mock analysis if LLM not available
                return {
                    "diagnostic_analysis": "Mock analysis - LLM not configured. Please add your OpenAI API key to .env file.",
                    "formatted_report": "Mock report - LLM not configured. Please add your OpenAI API key to .env file.",
                    "summary": "Analysis requires API key configuration"
                }
            

            diagnostic_result = self.diagnostic_chain.run({
                "clinical_case": clinical_case,
                "clinical_notes": clinical_notes,
                "lab_data": lab_data,
                "image_findings": image_findings,
                "documents": documents,
                "document_types": document_types
            })
            
            report = self.report_chain.run({
                "diagnosis": diagnostic_result,
                "patient_info": f"Case Summary: {clinical_case[:200]}..."
            })
            
            return {
                "diagnostic_analysis": diagnostic_result,
                "formatted_report": report,
                "summary": self._extract_summary(diagnostic_result)
            }
        except Exception as e:
            return {
                "error": str(e),
                "diagnostic_analysis": "Error occurred during analysis",
                "formatted_report": "Error occurred during analysis",
                "summary": "Analysis failed"
            }
    
    def _extract_summary(self, diagnostic_text):
        """Extract key summary from diagnostic analysis"""
        lines = diagnostic_text.split('\n')
        summary_lines = []
        for line in lines:
            if any(key in line.lower() for key in ['diagnosis', 'recommend', 'urgent', 'key finding']):
                summary_lines.append(line)
        return '\n'.join(summary_lines[:5]) if summary_lines else "No summary available"