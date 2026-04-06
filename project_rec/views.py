
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
import mysql.connector
import bcrypt
import jwt
import datetime
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.contrib import messages
from django.conf import settings
import jwt
import json
import re


SECRET_KEY = "key"


def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="murthy8008",
        database="project_recruitment"
    )


@csrf_exempt
def login_view(request):
    if request.method == "POST":
        email = request.POST["email"]
        password = request.POST["password"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT id, password FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user:
            stored_hash = user["password"]
            try:
                if bcrypt.checkpw(password.encode(), stored_hash.encode()):
                    token = jwt.encode(
                        {"user_id": user["id"], "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)},
                        SECRET_KEY,
                        algorithm="HS256"
                    )

                    response = redirect("home")
                    response.set_cookie("jwt_token", token)
                    return response
                else:
                    return render(request, "login.html", {"error": "Invalid email or password"})
            except ValueError as e:
                return render(request, "login.html", {"error": f"Password verification failed: {str(e)}"})
        else:
            return render(request, "login.html", {"error": "User not found"})

    return render(request, "login.html")


@csrf_exempt


def register_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        branch = request.POST["branch"]
        graduation_year = request.POST["graduation_year"]

        allowed_emails = []
        try:
            import os

            file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'project_rec', 'allowed_emails.txt')

            if os.path.exists(file_path):
                with open(file_path, 'r') as file:
                    for line in file:
                        emails = [email.strip() for email in line.split(',')]
                        allowed_emails.extend(emails)

                print(f"Loaded {len(allowed_emails)} emails from {file_path}")
            else:
                print(f"Could not find file at: {file_path}")
                return render(request, "register.html", {
                    "error": "Email validation file not found. Please contact administrator."
                })
        except Exception as e:
            print(f"Error reading email file: {str(e)}")
            return render(request, "register.html", {
                "error": f"Error reading email validation file: {str(e)}"
            })

        # Check if the email is in the allowed list
        if email in allowed_emails:
            print(f"Email {email} is in the allowed list")
        else:
            print(f"Email {email} is NOT in the allowed list")
            print(f"Allowed emails: {allowed_emails}")
            return render(request, "register.html", {
                "error": "This email is not authorized for registration."
            })

        hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        connection = get_db_connection()
        cursor = connection.cursor()

        # Check if email already exists in database
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()
        if existing_user:
            print(f"Email {email} already exists in database")
            cursor.close()
            connection.close()
            return render(request, "register.html", {
                "error": "Email already registered!"
            })

        print(f"Email {email} is not registered yet, proceeding with registration")

        cursor.execute(
            "INSERT INTO users (username, email, password, branch, graduation_year) VALUES (%s, %s, %s, %s, %s)",
            (username, email, hashed_password, branch, graduation_year)
        )
        connection.commit()

        cursor.close()
        connection.close()

        return render(request, "login.html", {"success": "Registration successful!"})

    return render(request, "register.html")


def logout_view(request):
    response = redirect("login")
    response.delete_cookie("jwt_token")
    return response

from django.shortcuts import render, redirect

def home_view(request):
    token = request.COOKIES.get("jwt_token")
    if not token or not is_valid_token(token):  # Add a function to validate the token
        return redirect("login")
    return render(request, "home.html")

def is_valid_token(token):
    # Implement token validation logic (e.g., decode and verify)
    return True  # Replace with actual validation



import requests
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import jwt
import os


import requests





@csrf_exempt
def post_question(request):
    if request.method == "POST":
        category = request.POST.get("category")
        title = request.POST.get("title")
        description = request.POST.get("description")
        language= request.POST.get("language")
        token = request.COOKIES.get("jwt_token") 
        if not token:
            return redirect("login")

        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user_id = payload["user_id"]
        except jwt.ExpiredSignatureError:
            return redirect("login")

        
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
                INSERT INTO post_questions (user_id, category, title, description, language)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, category, title, description, language))

        conn.commit()
        cursor.close()
        conn.close()

        messages.success(request, "Your question has been posted!")
        return redirect("home")

    return render(request, "post_question.html")




def share_experience(request):
    if request.method == "POST":
        company_name = request.POST.get("company_name")
        role = request.POST.get("role")
        description = request.POST.get("description")
        
        token = request.COOKIES.get("jwt_token")
        if not token:
            return redirect("login")
        
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user_id = payload["user_id"]
        except jwt.ExpiredSignatureError:
            return redirect("login")
        
        if company_name and role and description:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO shared_experiences (user_id, company_name, role, description)
                VALUES (%s, %s, %s, %s)
            """, (user_id, company_name, role, description))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            messages.success(request, "Experience shared successfully!")
            return redirect("home")
    
    return render(request, "experience.html")

def like_experience(request, experience_id):
    if request.method != "POST":
        return redirect("learn_from_peers")
    
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["user_id"]
    except (jwt.ExpiredSignatureError, jwt.InvalidSignatureError, jwt.DecodeError):
        return redirect("login")
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT * FROM experience_likes 
        WHERE user_id = %s AND experience_id = %s
    """, (user_id, experience_id))
    
    already_liked = cursor.fetchone()
    
    if already_liked:
        cursor.execute("""
            DELETE FROM experience_likes 
            WHERE user_id = %s AND experience_id = %s
        """, (user_id, experience_id))
        
        cursor.execute("""
            UPDATE shared_experiences
            SET likes = likes - 1
            WHERE id = %s
        """, (experience_id,))
        
        messages.success(request, "You unliked this experience.")
    else:
        cursor.execute("""
            INSERT INTO experience_likes (user_id, experience_id)
            VALUES (%s, %s)
        """, (user_id, experience_id))
        
        cursor.execute("""
            UPDATE shared_experiences
            SET likes = likes + 1
            WHERE id = %s
        """, (experience_id,))
        
        messages.success(request, "You liked this experience!")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    # For AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    return redirect("learn_from_peers")


def dislike_experience(request, experience_id):
    if request.method != "POST":
        return redirect("learn_from_peers")
        
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")
        
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["user_id"]
    except (jwt.ExpiredSignatureError, jwt.InvalidSignatureError, jwt.DecodeError):
        return redirect("login")
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT * FROM experience_dislikes 
        WHERE user_id = %s AND experience_id = %s
    """, (user_id, experience_id))
    
    already_disliked = cursor.fetchone()
    
    if already_disliked:
        cursor.execute("""
            DELETE FROM experience_dislikes 
            WHERE user_id = %s AND experience_id = %s
        """, (user_id, experience_id))
        
        cursor.execute("""
            UPDATE shared_experiences
            SET dislikes = dislikes - 1
            WHERE id = %s
        """, (experience_id,))
        
        messages.success(request, "You removed your dislike from this experience.")
    else:
        # Check if user already liked this experience
        cursor.execute("""
            SELECT * FROM experience_likes 
            WHERE user_id = %s AND experience_id = %s
        """, (user_id, experience_id))
        
        already_liked = cursor.fetchone()
        
        # If already liked, remove the like first
        if already_liked:
            cursor.execute("""
                DELETE FROM experience_likes 
                WHERE user_id = %s AND experience_id = %s
            """, (user_id, experience_id))
            
            cursor.execute("""
                UPDATE shared_experiences
                SET likes = likes - 1
                WHERE id = %s
            """, (experience_id,))
        
        # Now add the dislike
        cursor.execute("""
            INSERT INTO experience_dislikes (user_id, experience_id)
            VALUES (%s, %s)
        """, (user_id, experience_id))
        
        cursor.execute("""
            UPDATE shared_experiences
            SET dislikes = dislikes + 1
            WHERE id = %s
        """, (experience_id,))
        
        messages.success(request, "You disliked this experience.")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    # For AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    return redirect("learn_from_peers")

@csrf_exempt
def profile_view(request):
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["user_id"]
    except jwt.ExpiredSignatureError:
        return redirect("login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT username, email, branch, graduation_year FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:
        return render(request, "profile.html", {"user": user})
    else:
        return render(request, "profile.html", {"error": "User not found"})

def learn_from_peers(request):
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["user_id"]
    except (jwt.ExpiredSignatureError, jwt.InvalidSignatureError, jwt.DecodeError):
        return redirect("login")
    
    search_query = request.GET.get('company', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = """
        SELECT se.id, se.user_id, se.company_name, se.role, se.description, se.likes, se.dislikes,
               u.username, u.branch, u.graduation_year,
               EXISTS(SELECT 1 FROM experience_likes el WHERE el.experience_id = se.id AND el.user_id = %s) AS liked_by_user,
               EXISTS(SELECT 1 FROM experience_dislikes ed WHERE ed.experience_id = se.id AND ed.user_id = %s) AS disliked_by_user
        FROM shared_experiences se
        JOIN users u ON se.user_id = u.id
    """
    
    if search_query:
        query += " WHERE se.company_name LIKE %s"
        cursor.execute(query, (user_id, user_id, f"%{search_query}%"))
    else:
        cursor.execute(query, (user_id, user_id))
    
    experiences = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    context = {
        'experiences': experiences,
        'search_query': search_query
    }
    
    return render(request, "learn_from_peers.html", context)


def internship_options(request):
    user_email = None
    token = request.COOKIES.get("jwt_token")

    if token:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user_id = payload["user_id"]

            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT email FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user:
                user_email = user["email"]
        except jwt.ExpiredSignatureError:
            pass

    return render(request, "internship_options.html", {"user_email": user_email})

@csrf_exempt
def post_internship(request):
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["user_id"]
    except jwt.ExpiredSignatureError:
        return redirect("login")


    
    if request.method == "POST":
        company_name = request.POST.get("company_name")
        role = request.POST.get("role")
        eligibility = request.POST.get("eligibility")
        apply_link = request.POST.get("apply_link")
        deadline = request.POST.get("deadline")
        stipend = request.POST.get("stipend")

        if company_name and role and eligibility and apply_link and deadline:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO internship_opportunities (company_name, role, eligibility, apply_link, deadline, stipend)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (company_name, role, eligibility, apply_link, deadline, stipend))

            conn.commit()
            cursor.close()
            conn.close()

            messages.success(request, "Internship posted successfully!")
            return redirect("view_internships")

    return render(request, "post_internship.html")

def view_internships(request):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT company_name, role, eligibility, apply_link, deadline, stipend
        FROM internship_opportunities
        ORDER BY deadline ASC
    """)
    internships = cursor.fetchall()

    cursor.close()
    conn.close()

    return render(request, "view_internships.html", {"internships": internships})



def show_questions(request):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT pq.id, pq.title, pq.description, pq.category, pq.language, pq.created_at, u.username
        FROM post_questions pq
        JOIN users u ON pq.user_id = u.id
        ORDER BY pq.created_at DESC
    """)
    questions = cursor.fetchall()

    cursor.close()
    conn.close()

    return render(request, "questions.html", {"questions": questions})


def answer_question(request, question_id):
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["user_id"]
    except jwt.ExpiredSignatureError:
        return redirect("login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM post_questions WHERE id = %s", (question_id,))
    question = cursor.fetchone()

    if not question:
        cursor.close()
        conn.close()
        return render(request, "404.html", status=404)

    if request.method == "POST":
        answer_text = request.POST.get("answer_text")
        if answer_text:
            cursor.execute("""
                INSERT INTO post_answers (user_id, question_id, answer_text)
                VALUES (%s, %s, %s)
            """, (user_id, question_id, answer_text))
            conn.commit()

            messages.success(request, "Your answer has been submitted!")
            cursor.close()
            conn.close()
            return redirect("show_questions")

    cursor.close()
    conn.close()
    return render(request, "answer_question.html", {"question": question})


def my_questions(request):
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["user_id"]
    except jwt.ExpiredSignatureError:
        return redirect("login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM post_questions
        WHERE user_id = %s
        ORDER BY created_at DESC
    """, (user_id,))

    questions = cursor.fetchall()

    cursor.close()
    conn.close()

    return render(request, "my_questions.html", {"questions": questions})
def about_view(request):
    return render(request, 'about.html')

def search_internship(request):
    internships = []
    role_query = request.GET.get('role', '')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT DISTINCT role
        FROM internship_opportunities
    """)
    roles = cursor.fetchall()  
    if role_query:
        cursor.execute("""
            SELECT company_name, role, description, location, eligibility, apply_link, deadline, stipend
            FROM internship_opportunities
            WHERE role LIKE %s
            ORDER BY deadline ASC
        """, [f'%{role_query}%'])
        internships = cursor.fetchall()

    cursor.close()
    conn.close()

    return render(request, 'search_internship.html', {'internships': internships, 'role': role_query, 'roles': roles})




def view_answered_questions(request):
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return redirect("login")

    query = request.GET.get("q", "").strip()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if query:
        cursor.execute("""
            SELECT 
                q.id AS question_id,
                q.title,
                q.description,
                q.language,
                q.category,
                q.created_at AS question_posted_at,
                a.id AS answer_id,
                a.answer_text,
                a.user_id AS answered_by_user,
                a.created_at AS answered_at
            FROM 
                post_questions q
            JOIN 
                post_answers a ON q.id = a.question_id
            WHERE 
                q.title LIKE %s OR
                q.description LIKE %s OR
                a.answer_text LIKE %s
            ORDER BY 
                q.created_at DESC, a.created_at DESC;
        """, [f"%{query}%", f"%{query}%", f"%{query}%"])
    else:
        cursor.execute("""
            SELECT 
                q.id AS question_id,
                q.title,
                q.description,
                q.language,
                q.category,
                q.created_at AS question_posted_at,
                a.id AS answer_id,
                a.answer_text,
                a.user_id AS answered_by_user,
                a.created_at AS answered_at
            FROM 
                post_questions q
            JOIN 
                post_answers a ON q.id = a.question_id
            ORDER BY 
                q.created_at DESC, a.created_at DESC;
        """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    grouped_data = {}
    for row in rows:
        qid = row["question_id"]
        if qid not in grouped_data:
            grouped_data[qid] = {
                "question_id": qid,
                "title": row["title"],
                "description": row["description"],
                "language": row["language"],
                "category": row["category"],
                "question_posted_at": row["question_posted_at"],
                "answers": []
            }
        grouped_data[qid]["answers"].append({
            "answer_id": row["answer_id"],
            "answer_text": row["answer_text"],
            "answered_by_user": row["answered_by_user"],
            "answered_at": row["answered_at"]
        })

    answered_questions = list(grouped_data.values())

    return render(request, "answered.html", {
        "answered_questions": answered_questions,
        "search_query": query,
        "message": "No results found." if query and not answered_questions else None
    })
def share_resources(request):
    if request.method == "POST":
        resource_name = request.POST.get("resource_name")
        resource_link = request.POST.get("resource_link")

        token = request.COOKIES.get("jwt_token")
        if not token:
            return redirect("login")

        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user_id = payload["user_id"]
        except jwt.ExpiredSignatureError:
            return redirect("login")

        if resource_name and resource_link:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO resources (topic,link, userId)
                VALUES (%s, %s, %s)
            """, (resource_name, resource_link,user_id))

            conn.commit()
            cursor.close()
            conn.close()

            return redirect("home")

    return render(request, "share_resource.html")
def view_resources(request):
    token = request.COOKIES.get("jwt_token")
    if not token:
        return redirect("login")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return redirect("login")

    query = request.GET.get("q", "").strip()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if query:
        cursor.execute("""
            SELECT sr.topic, sr.link, sr.userId, u.username
            FROM resources sr
            JOIN users u ON sr.userId = u.id
            WHERE sr.topic LIKE %s
        """, [f"%{query}%"])
    else:
        cursor.execute("""
            SELECT sr.topic, sr.link, sr.userId, u.username
            FROM resources sr
            JOIN users u ON sr.userId = u.id
        """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    resources = []
    for row in rows:
        resources.append({
            "topic": row["topic"],
            "link": row["link"],
            "userId": row["userId"],
            "username": row["username"]
        })

    return render(request, "view_resources.html", {
        "resources": resources,
        "search_query": query,
        "message": "No resources found for this topic." if query and not resources else None
    })

def resources_options(request):
    user_email = None
    token = request.COOKIES.get("jwt_token")

    if token:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user_id = payload["user_id"]

            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT email FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user:
                user_email = user["email"]
        except jwt.ExpiredSignatureError:
            pass

    return render(request, "resources_options.html", {"user_email": user_email})
