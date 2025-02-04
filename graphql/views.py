from django.shortcuts import render
from django.http import JsonResponse
from .helpers.db_graph_query import GraphQL
from django.views.decorators.csrf import csrf_exempt
import json
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import os
# Create your views here.


@csrf_exempt
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def graphQL(request, model, method):
    
    """
    """
    gql = GraphQL()
    host = request.get_host().split(':')[0]  # Get the host without the port
    if os.environ.get('ERP_STACK_HOST') == host:
        host = 'default'
    else: 
        host = host.replace('.', '_')

    
     # Vérifiez si la table existe
    if not gql.table_exists(model, host):
        return JsonResponse({f'error': f'La table demandée n\'existe pas dans -> {host}'}, status=404)
    
    body = json.loads(request.body) if request.body else None 
    if method == "get": 
        data = body
        data['table_name'] = model 
        if 'depth' not in data:
            data['depth'] = 0
        result, total_rows, total_pages = gql.select_from_table_depth(data, host)
        return JsonResponse({ 
            "datas": result,
            "total_rows": total_rows, 
            "total_pages" : total_pages, 
        })
    elif method == "post":
        data = body
        data['table_name'] = model
        result = gql.insert_into_table(data, host)
        return JsonResponse({  
            "datas": result
        })
    elif method == "put":
        data = body
        data['table_name'] = model
        result = gql.update_table(data, host)
        return JsonResponse({ 
            "datas": result
        })
    elif method == "delete":
        data = body
        data['table_name'] = model
        result = gql.delete_from_table(data, host)
        return JsonResponse({ 
            "datas": result
        })