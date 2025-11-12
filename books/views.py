from django.shortcuts import render
from rest_framework import viewsets
from .serializer import BookSerializer, BurrowBookSerializer, UserSerializer
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status



books = []
users = []
borrowed_books = []

class BookViewSet(viewsets.GenericViewSet):
    queryset = None
    serializer_class = BookSerializer
    
    @action(
        methods = ["POST"],
        detail= False,
    )
    def book(self, request):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            title = serializer.validated_data.get("title")
            author = serializer.validated_data.get("author")
            book_id = len(books) + 1
            
            book = {
                "id": book_id,
                "title": title,
                "author": author,
            }
            
            books.append(book)
            return Response({"status": "book added", "book": book}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
 
    @action(
        methods = ["POST"],
        detail= False,
        serializer_class= BurrowBookSerializer,
    )
    def borrow(self, request):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            book_id = serializer.validated_data.get("book_id")
            user_id = serializer.validated_data.get("user_id")
            user_arr = []
            book_arr = []
            
            for user in users:
                for key, value in user.items():
                    user_arr.append(value)
                
                if user_id not in user_arr:
                    return Response({"status": "user not found"}, status=status.HTTP_404_NOT_FOUND)
            
            for book in books:
                for key, value in book.items():
                    book_arr.append(value)
                    
                if book_id  in book_arr:
                    data = {
                        user_id: user_id,
                        book_id: book_id,
                    }
                    borrowed_books.append(data)
                    return Response({"status": "book borrowed", "book": book}, status=status.HTTP_200_OK)
                
                else:
                    return Response({"status": "Book borrowed successfully"}, status=status.HTTP_404_NOT_FOUND)
                    
            return Response({"status": "book not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(
        methods = ["GET"],
        detail= False,
        url_path= r'users/(?P<id>\d+)/borrowed',

    )
    def list_burrowed_books(self, request, id):
        try:
            user_id = int(id)
            
            user_exists = any(user.get("id") == user_id for user in users)
            if not user_exists:
                return Response({"status": "user not found"}, status=status.HTTP_404_NOT_FOUND)
            
            user_borrowed_books = []
            for borrow_record in borrowed_books:
                if borrow_record.get("user_id") == user_id:
                    book = next(
                        (b for b in books if b.get("id") == borrow_record.get("book_id")), 
                        None
                    )
                    if book:
                        user_borrowed_books.append(book)
            
            return Response(
                {"user_id": user_id, "borrowed_books": user_borrowed_books}, 
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)


    @action(
        methods=["POST"],
        detail=False, 
        serializer_class= UserSerializer,   
    )
    def users(self, request):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            name = serializer.validated_data.get("name")
            user_id = len(users) + 1
            
            user = {
                "id": user_id,
                "name": name,
            }
            users.append(user)
            return Response({"status": "user added", "user": user}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)