from celery import shared_task
import core.utils as cult
from .models import *
from core.models import User

@shared_task()
def run_job(job_id, db_name: str = "default"):
    try:
        job = Job.objects.using(db_name).filter(id=job_id)
        if not job.exists :
            return
        job = job[0]
        job_template: JobTemplate =  job.task
        job.results = cult.call_function_by_name(job_template.target, job.data)
        job.status = True
    except Exception as e:
        print(f'Problème lors de l\'éxécution de la job : {job_id}')
        print(e)
        pass


def job(args: dict):
    try:
        job_temaplate = JobTemplate.objects.using(args['db']).filter(id=args['id'])
        if not job_temaplate.exists(): 
            return
        job_temaplate = job_temaplate[0]
        job = Job()
        job.data = args
        if  'username' in args.keys() :
            user: User = User.objects.using(args['db']).get(username = args['username'])
            if user.exists() :
                job.user = user[0]
        job.task = job_temaplate
        job.save(using=args['db'])

        run_job.delay(job.id, args['db'])
    except Exception as e: 
        print(f'Error job : {args['id']}')
        print(e)
        pass
    
