"""Create test PDF files for upload testing"""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from pathlib import Path

def create_diabetes_pdf():
    """Create a diabetes guide PDF"""
    output_path = Path(__file__).parent.parent / "test_files" / "diabetes_guide.pdf"
    output_path.parent.mkdir(exist_ok=True)
    
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("<b>Diabetes Management Guide</b>", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Content
    content = """
    <b>Type 2 Diabetes Overview</b><br/><br/>
    Type 2 diabetes is a chronic condition that affects how your body processes blood sugar (glucose). 
    It occurs when your body becomes resistant to insulin or doesn't produce enough insulin.<br/><br/>
    
    <b>Symptoms of Diabetes</b><br/><br/>
    Common symptoms include increased thirst, frequent urination, extreme hunger, unexplained weight loss, 
    fatigue, blurred vision, slow-healing sores, and frequent infections.<br/><br/>
    
    <b>Blood Sugar Monitoring</b><br/><br/>
    Regular blood sugar monitoring is essential for diabetes management. Target blood glucose levels:
    Fasting (before meals): 80-130 mg/dL. Post-meal (2 hours after eating): Less than 180 mg/dL. 
    A1C level: Below 7% for most adults.<br/><br/>
    
    <b>Dietary Recommendations</b><br/><br/>
    A healthy diet is crucial for diabetes management. Focus on whole grains, vegetables, and lean proteins. 
    Limit refined sugars and processed foods. Control portion sizes. Eat regular meals at consistent times. 
    Choose foods with low glycemic index.<br/><br/>
    
    <b>Exercise and Physical Activity</b><br/><br/>
    Regular exercise helps improve insulin sensitivity. Aim for at least 150 minutes of moderate-intensity 
    exercise per week. Include both aerobic exercise and strength training. Activities like walking, 
    swimming, and cycling are excellent choices. Always check blood sugar before and after exercise.<br/><br/>
    
    <b>Medication Management</b><br/><br/>
    Common diabetes medications include Metformin (first-line treatment), Sulfonylureas (stimulate insulin 
    production), DPP-4 inhibitors, and insulin therapy for advanced cases.<br/><br/>
    
    <b>Complications Prevention</b><br/><br/>
    Long-term complications can affect various organs including heart disease, kidney damage, eye problems, 
    nerve damage, and foot problems. Regular check-ups and proper management are essential.<br/><br/>
    
    Remember: Diabetes is a manageable condition with proper care, medication, and lifestyle modifications. 
    Always consult with your healthcare provider before making significant changes to your treatment plan.
    """
    
    story.append(Paragraph(content, styles['Normal']))
    doc.build(story)
    print(f"Created: {output_path}")

def create_first_aid_pdf():
    """Create a first aid guide PDF"""
    output_path = Path(__file__).parent.parent / "test_files" / "first_aid_guide.pdf"
    output_path.parent.mkdir(exist_ok=True)
    
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    title = Paragraph("<b>First Aid Basics - Essential Medical Guide</b>", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    content = """
    <b>CPR (Cardiopulmonary Resuscitation)</b><br/><br/>
    CPR is a life-saving technique used when someone's breathing or heartbeat has stopped.<br/><br/>
    
    <b>Steps for Adult CPR:</b><br/>
    1. Check for responsiveness and call emergency services (911)<br/>
    2. Open the airway by tilting the head back and lifting the chin<br/>
    3. Check for breathing (look, listen, feel for 10 seconds)<br/>
    4. If not breathing, start chest compressions: Place hands on center of chest, compress 2 inches deep 
    at 100-120 compressions per minute<br/>
    5. After 30 compressions, give 2 rescue breaths if trained<br/>
    6. Continue until help arrives or person starts breathing<br/><br/>
    
    <b>Choking First Aid</b><br/><br/>
    For adults and children over 1 year: Use the Heimlich maneuver. Stand behind the person, place hands 
    above the navel, make a fist with one hand, grasp with the other, and give quick upward thrusts.<br/><br/>
    
    For infants under 1 year: Alternate 5 back blows and 5 chest thrusts. Hold infant face down on your 
    forearm, support head and neck, give firm back blows between shoulder blades.<br/><br/>
    
    <b>Burns Treatment</b><br/><br/>
    First-Degree Burns: Cool the burn with cool (not cold) water for 10-15 minutes, apply aloe vera or 
    moisturizer, cover with sterile bandage.<br/><br/>
    
    Second-Degree Burns: Follow first-degree treatment, do not break blisters, seek medical attention if 
    burn is large or on sensitive areas.<br/><br/>
    
    Third-Degree Burns: Call emergency services immediately, do not remove clothing stuck to burn, cover 
    with clean, dry cloth, elevate burned area if possible.<br/><br/>
    
    <b>Cuts and Wounds</b><br/><br/>
    For minor cuts: Stop bleeding by applying direct pressure with clean cloth, clean wound with running 
    water, apply antibiotic ointment, cover with sterile bandage, change bandage daily.<br/><br/>
    
    For deep wounds: Apply direct pressure to stop bleeding, elevate injured area, call emergency services 
    if bleeding is severe, do not remove embedded objects.<br/><br/>
    
    <b>Allergic Reactions</b><br/><br/>
    Mild Allergic Reaction: Take antihistamine medication, apply cold compress to reduce swelling, monitor 
    for worsening symptoms.<br/><br/>
    
    Severe Allergic Reaction (Anaphylaxis): Use epinephrine auto-injector if available, call emergency 
    services immediately, lie down with legs elevated. Symptoms include difficulty breathing, swelling of 
    face/throat, rapid pulse.<br/><br/>
    
    Remember: In any emergency situation, call emergency services (911) immediately if the situation is 
    life-threatening. Always prioritize safety and seek professional medical help when needed.
    """
    
    story.append(Paragraph(content, styles['Normal']))
    doc.build(story)
    print(f"Created: {output_path}")

if __name__ == "__main__":
    print("Creating test PDF files...")
    create_diabetes_pdf()
    create_first_aid_pdf()
    print("✓ Test PDFs created successfully!")

