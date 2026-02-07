"""
Sample data setup script for Student Buddy MVP
Run with: python manage.py shell < setup_sample_data.py
"""

from accounts.models import User
from learning.models import Semester, Subject, Unit, Concept
from quizzes.models import Question, Choice, Quiz, QuizQuestion
from gamification.models import Badge, UserPoints, Streak

# Create superuser if not exists
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        username='admin',
        email='admin@studentbuddy.com',
        password='admin123',
        role='admin'
    )
    print("✅ Created admin user (username: admin, password: admin123)")

# Create a test student
if not User.objects.filter(username='student1').exists():
    student = User.objects.create_user(
        username='student1',
        email='student@test.com',
        password='student123',
        role='student',
        first_name='Test',
        last_name='Student'
    )
    UserPoints.objects.create(user=student, total_points=100)
    Streak.objects.create(user=student, current_streak=3, longest_streak=5)
    print("✅ Created test student (username: student1, password: student123)")

# Create sample semester
semester, created = Semester.objects.get_or_create(
    name='Semester 4',
    year=2026,
    defaults={'is_active': True, 'description': 'Fourth semester courses'}
)
if created:
    print("✅ Created Semester 4")

# Create sample subjects
subjects_data = [
    {'name': 'Computer Networks', 'code': 'CS301', 'credits': 4},
    {'name': 'Database Systems', 'code': 'CS302', 'credits': 4},
    {'name': 'Operating Systems', 'code': 'CS303', 'credits': 3},
]

subjects = []
for data in subjects_data:
    subj, created = Subject.objects.get_or_create(
        name=data['name'],
        semester=semester,
        defaults={'code': data['code'], 'credits': data['credits']}
    )
    subjects.append(subj)
    if created:
        print(f"✅ Created subject: {data['name']}")

# Create units for Computer Networks
cn_units = [
    {'number': 1, 'name': 'Introduction to Networks', 'desc': 'Basics of computer networking'},
    {'number': 2, 'name': 'Network Models', 'desc': 'OSI and TCP/IP models'},
    {'number': 3, 'name': 'Data Link Layer', 'desc': 'Framing, error detection, MAC'},
    {'number': 4, 'name': 'Network Layer', 'desc': 'IP addressing and routing'},
]

units = []
for u in cn_units:
    unit, created = Unit.objects.get_or_create(
        subject=subjects[0],
        number=u['number'],
        defaults={'name': u['name'], 'description': u['desc']}
    )
    units.append(unit)
    if created:
        print(f"✅ Created unit: {u['name']}")

# Create concepts for Unit 2 (Network Models)
concepts_data = [
    {
        'name': 'OSI Model',
        'importance': 'high',
        'summary': 'The OSI (Open Systems Interconnection) model is a conceptual framework used to describe the functions of a networking system.',
        'detailed_notes': '''The OSI model divides network communication into seven distinct layers:

1. Physical Layer - Deals with physical connection, electrical signals
2. Data Link Layer - Handles framing, error detection, MAC addressing
3. Network Layer - Manages logical addressing and routing (IP)
4. Transport Layer - Provides end-to-end communication (TCP/UDP)
5. Session Layer - Manages sessions between applications
6. Presentation Layer - Data formatting, encryption, compression
7. Application Layer - User interfaces, email, file transfer''',
        'key_points': '''- 7 layers from Physical to Application
- Each layer has specific responsibilities
- Data encapsulation occurs at each layer
- Lower layers (1-4) are transport layers
- Upper layers (5-7) are application layers''',
        'tips': 'Remember: "Please Do Not Throw Sausage Pizza Away" for layer order!',
        'estimated_time': 45
    },
    {
        'name': 'TCP/IP Model',
        'importance': 'high',
        'summary': 'The TCP/IP model is the practical implementation of networking protocols used on the Internet.',
        'detailed_notes': '''TCP/IP has 4 layers:
1. Network Interface (Link) Layer
2. Internet Layer (IP)
3. Transport Layer (TCP/UDP)
4. Application Layer

This model is more practical than OSI and is the actual model used on the Internet.''',
        'key_points': '''- 4 layers vs OSI's 7 layers
- More practical, used in real networks
- IP handles routing
- TCP provides reliable delivery''',
        'tips': 'Compare TCP/IP layers with OSI layers in exams - common question!',
        'estimated_time': 30
    },
    {
        'name': 'Comparison: OSI vs TCP/IP',
        'importance': 'medium',
        'summary': 'Understanding the differences and similarities between OSI and TCP/IP models.',
        'detailed_notes': '''Key Differences:
- OSI is theoretical, TCP/IP is practical
- OSI has 7 layers, TCP/IP has 4
- OSI came before TCP/IP
- TCP/IP is protocol-specific''',
        'key_points': '''- OSI = Reference model
- TCP/IP = Practical model
- Both use layered approach
- TCP/IP is internet standard''',
        'tips': 'Draw a side-by-side comparison table in exams!',
        'estimated_time': 20
    }
]

created_concepts = []
for i, c in enumerate(concepts_data):
    concept, created = Concept.objects.get_or_create(
        name=c['name'],
        unit=units[1],  # Unit 2 - Network Models
        defaults={
            'order': i,
            'importance': c['importance'],
            'summary': c['summary'],
            'detailed_notes': c['detailed_notes'],
            'key_points': c['key_points'],
            'tips': c['tips'],
            'estimated_time': c['estimated_time']
        }
    )
    created_concepts.append(concept)
    if created:
        print(f"✅ Created concept: {c['name']}")

# Create a quiz
quiz, created = Quiz.objects.get_or_create(
    title='Network Models Quiz',
    unit=units[1],
    defaults={
        'description': 'Test your understanding of OSI and TCP/IP models',
        'time_limit': 10,
        'passing_score': 60
    }
)
if created:
    print("✅ Created quiz: Network Models Quiz")

# Create questions
questions_data = [
    {
        'text': 'How many layers does the OSI model have?',
        'difficulty': 'easy',
        'choices': [
            ('4', False),
            ('5', False),
            ('7', True),
            ('9', False),
        ],
        'explanation': 'The OSI model has exactly 7 layers: Physical, Data Link, Network, Transport, Session, Presentation, and Application.'
    },
    {
        'text': 'Which layer of the OSI model handles IP addressing?',
        'difficulty': 'medium',
        'choices': [
            ('Data Link Layer', False),
            ('Network Layer', True),
            ('Transport Layer', False),
            ('Application Layer', False),
        ],
        'explanation': 'The Network Layer (Layer 3) handles logical addressing including IP addresses and routing.'
    },
    {
        'text': 'TCP operates at which layer of the OSI model?',
        'difficulty': 'medium',
        'choices': [
            ('Network Layer', False),
            ('Transport Layer', True),
            ('Session Layer', False),
            ('Data Link Layer', False),
        ],
        'explanation': 'TCP (Transmission Control Protocol) operates at the Transport Layer (Layer 4).'
    },
]

for i, q in enumerate(questions_data):
    question, created = Question.objects.get_or_create(
        text=q['text'],
        unit=units[1],
        defaults={
            'question_type': 'mcq',
            'difficulty': q['difficulty'],
            'explanation': q['explanation'],
            'concept': created_concepts[0] if i == 0 else None
        }
    )
    if created:
        print(f"✅ Created question: {q['text'][:30]}...")
        for choice_text, is_correct in q['choices']:
            Choice.objects.create(question=question, text=choice_text, is_correct=is_correct)
        QuizQuestion.objects.get_or_create(quiz=quiz, question=question, defaults={'order': i})

# Create badges
badges_data = [
    {'name': 'First Steps', 'icon': '👶', 'description': 'Complete your first concept', 'type': 'bronze', 'concepts_required': 1},
    {'name': 'Quiz Master', 'icon': '🧠', 'description': 'Complete 5 quizzes', 'type': 'silver', 'quizzes_required': 5},
    {'name': 'Week Warrior', 'icon': '🔥', 'description': 'Maintain a 7-day streak', 'type': 'gold', 'streak_required': 7},
    {'name': 'Century Club', 'icon': '💯', 'description': 'Earn 100 points', 'type': 'bronze', 'points_required': 100},
    {'name': 'Perfect Score', 'icon': '⭐', 'description': 'Get 100% on any quiz', 'type': 'gold', 'accuracy_required': 100},
]

for b in badges_data:
    badge, created = Badge.objects.get_or_create(
        name=b['name'],
        defaults={
            'icon': b['icon'],
            'description': b['description'],
            'badge_type': b['type'],
            'points_required': b.get('points_required', 0),
            'quizzes_required': b.get('quizzes_required', 0),
            'concepts_required': b.get('concepts_required', 0),
            'streak_required': b.get('streak_required', 0),
            'accuracy_required': b.get('accuracy_required', 0),
        }
    )
    if created:
        print(f"✅ Created badge: {b['name']}")

print("\n" + "="*50)
print("🎉 Sample data setup complete!")
print("="*50)
print("\nYou can now:")
print("1. Run: python manage.py runserver")
print("2. Visit: http://127.0.0.1:8000")
print("3. Login with: admin / admin123")
print("   Or: student1 / student123")
