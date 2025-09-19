from rest_framework.response import Response
from rest_framework.views import APIView


class DummyView(APIView):
    def get(self, request):
        return Response(status=200)

    def post(self, request):
        return Response(status=200)
