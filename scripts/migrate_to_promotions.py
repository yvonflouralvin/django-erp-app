from tenant.models import *
from uscitech_academy.models import *
from isp_stage.models import *


def run():
    # tenants = Tenant.objects.all()
    # for tenant in tenants :
    #     t = tenant.user
        
    #Promotions 
    prs = Promotion.objects.all()
    for pr in prs :
        pr.academicyear = AcademicYear.objects.get(name="2024-2025")
        pr.save()

    #Students
    sts = Student.objects.all()
    for st in sts :
        st.academicyear = AcademicYear.objects.get(name="2024-2025")
        st.save()

    #Stages
    sts = Stage.objects.all()
    for st in sts :
        st.academicyear = AcademicYear.objects.get(name="2024-2025")
        st.save()

    #ProjetTutore
    prts = ProjetTutore.objects.all()
    for prt in prts :
        prt.academicyear = AcademicYear.objects.get(name="2024-2025")
        prt.save()

    #StudentMemoire
    sms = StudentMemoire.objects.all()
    for sm in sms :
        sm.academicyear = AcademicYear.objects.get(name="2024-2025")
        sm.save()
    
    #DirecteurTravaux
    dts = DirecteurTravaux.objects.all()
    for dt in dts :
        dt.academicyear = AcademicYear.objects.get(name="2024-2025")
        dt.save()
    
    #StageMaster
    sms = StageMaster.objects.all()
    for sm in sms :
        sm.academicyear = AcademicYear.objects.get(name="2024-2025")
        sm.save()
    
    #DeptRechercheOfficier
    dros = DeptRechercheOfficier.objects.all()
    for dro in dros :
        dro.academicyear = AcademicYear.objects.get(name="2024-2025")
        dro.save()
    
    #ProjetTutoreSubmission
    pts = ProjetTutoreSubmission.objects.all()
    for pt in pts :
        pt.academicyear = AcademicYear.objects.get(name="2024-2025")
        pt.save()
    
    #StudentMemoireSubmission
    sms = StudentMemoireSubmission.objects.all()
    for sm in sms :
        sm.academicyear = AcademicYear.objects.get(name="2024-2025")
        sm.save()
    
    dpsetting = DepartmentSettings.objects.all()
    for dp in dpsetting :
        dp.academicyear = AcademicYear.objects.get(name="2024-2025")
        dp.save()   