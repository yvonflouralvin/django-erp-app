from tenant.models import *
from uscitech_academy.models import *
from isp_stage.models import *


def run():
    tenants = Tenant.objects.all()
    for tenant in tenants :
        t = tenant.user
        
        #Promotions 
        prs = Promotion.objects.using(t).all()
        for pr in prs :
            pr.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            pr.save()

        #Students
        sts = Student.objects.using(t).all()
        for st in sts :
            st.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            st.save()

        #Stages
        sts = Stage.objects.using(t).all()
        for st in sts :
            st.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            st.save()

        #ProjetTutore
        prts = ProjetTutore.objects.using(t).all()
        for prt in prts :
            prt.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            prt.save()

        #StudentMemoire
        sms = StudentMemoire.objects.using(t).all()
        for sm in sms :
            sm.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            sm.save()
        
        #DirecteurTravaux
        dts = DirecteurTravaux.objects.using(t).all()
        for dt in dts :
            dt.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            dt.save()
        
        #StageMaster
        sms = StageMaster.objects.using(t).all()
        for sm in sms :
            sm.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            sm.save()
        
        #DeptRechercheOfficier
        dros = DeptRechercheOfficier.objects.using(t).all()
        for dro in dros :
            dro.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            dro.save()
        
        #ProjetTutoreSubmission
        pts = ProjetTutoreSubmission.objects.using(t).all()
        for pt in pts :
            pt.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            pt.save()
        
        #StudentMemoireSubmission
        sms = StudentMemoireSubmission.objects.using(t).all()
        for sm in sms :
            sm.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            sm.save()
        
        dpsetting = DepartmentSetting.objects.using(t).all()
        for dp in dpsetting :
            dp.academicyear = AcademicYear.objects.using(t).get(name="2024-2025")
            dp.save()   