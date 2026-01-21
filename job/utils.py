from celery import shared_task
import core.utils as cult
from .models import *
from core.models import User
from core.tasks import send_job_answer

@shared_task()
def run_job(job_id, db_name: str = "default"):
    try:
        _job = Job.objects.using(db_name).filter(id=job_id)
        if not _job.exists :
            print(f'La job avec ID {job_id} \'existe pas et ne peut pas être exéctué !!')
            return
        _job = _job[0]
        job_template: JobTemplate =  _job.task
        _job.results = cult.call_function_by_name(job_template.target, _job.data)
        _job.status = True
        if _job.user != None :
            send_job_answer(_job.user.username, f'{_job.id}', _job.data)
    except Exception as e:
        print(f'Problème lors de l\'éxécution de la job : {job_id}')
        print(e)
        pass


def job(args: dict) -> Job | None:  
    """
        Cette fonction est appelé pour lancer un nouveau job    
    """
    print(f'Trying to subscrib for job :', args)
    try:
        job_temaplate = JobTemplate.objects.using(args['db']).filter(id=args['id'])
        if not job_temaplate.exists(): 
            return None
        job_temaplate = job_temaplate[0]
        _job = Job()
        _job.data = args
        if  'username' in args.keys() :
            user: User = User.objects.using(args['db']).get(username = args['username'])
            if user :
                _job.user = user
        _job.task = job_temaplate
        _job.save(using=args['db'])
        print(f'New Job Saved : {_job.id}', args)
        run_job.delay(_job.id, args['db'])
        return _job
    except Exception as e: 
        print(f'Error job : {args['id']}')
        print(e)
        return None
    
