from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import UploadedFile


def process_file(file_object):
    """
    Dummy file processing function.
    Actual processing will be added here later.
    """
    return 'File processed successfully'


@csrf_exempt
def upload_file(request):
    if request.method == 'POST':
        uploaded_file = request.FILES.get('file')

        if not uploaded_file:
            return JsonResponse(
                {'error': 'No file provided'},
                status=400
            )

        file_record = UploadedFile.objects.create(
            name=uploaded_file.name,
            file=uploaded_file,
            status='PROCESSING'
        )

        # Pass the saved file object to the processing function
        file_record.result = process_file(file_record.file)
        file_record.status = 'COMPLETED'
        file_record.save()

        return JsonResponse({
            'message': 'File uploaded and processed successfully',
            'id': file_record.id,
            'name': file_record.name,
            'status': file_record.status,
            'result': file_record.result,
            'file': file_record.file.url
        })

    return JsonResponse(
        {'error': 'Only POST requests are allowed'},
        status=405
    )


def get_file_result(request, file_id):
    if request.method == 'GET':
        try:
            file_record = UploadedFile.objects.get(id=file_id)
        except UploadedFile.DoesNotExist:
            return JsonResponse(
                {'error': 'File not found'},
                status=404
            )

        return JsonResponse({
            'id': file_record.id,
            'name': file_record.name,
            'status': file_record.status,
            'result': file_record.result,
            'file': file_record.file.url,
            'uploaded_at': file_record.uploaded_at,
        })

    return JsonResponse(
        {'error': 'Only GET requests are allowed'},
        status=405
    )
