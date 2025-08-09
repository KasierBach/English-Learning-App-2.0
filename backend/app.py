from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
import sqlite3
import hashlib
import jwt
import datetime
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'your-super-secret-key-here')
CORS(app)

# Database Models (OOP approach)
class Database:
    def __init__(self, db_name='english_app.db'):
        self.db_name = os.path.join(os.getcwd(), db_name)
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Topics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                level TEXT NOT NULL,
                description TEXT
            )
        ''')
        
        # Vocabularies table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vocabularies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                meaning TEXT NOT NULL,
                example TEXT,
                pronunciation TEXT,
                topic_id INTEGER,
                FOREIGN KEY (topic_id) REFERENCES topics (id)
            )
        ''')
        
        # Progress table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                vocab_id INTEGER,
                status TEXT DEFAULT 'not_learned',
                score INTEGER DEFAULT 0,
                last_reviewed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (vocab_id) REFERENCES vocabularies (id)
            )
        ''')
        
        # Quizzes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER,
                question TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                FOREIGN KEY (topic_id) REFERENCES topics (id)
            )
        ''')
        
        # Results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                quiz_id INTEGER,
                score REAL,
                total_questions INTEGER,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
            )
        ''')
        
        # Courses table (extended from topics)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                instructor_id INTEGER,
                price DECIMAL(10,2) DEFAULT 0.00,
                level TEXT NOT NULL,
                thumbnail TEXT,
                status TEXT DEFAULT 'draft',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (instructor_id) REFERENCES users (id)
            )
        ''')
        
        # Lessons table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER,
                title TEXT NOT NULL,
                content TEXT,
                video_url TEXT,
                audio_url TEXT,
                order_index INTEGER DEFAULT 0,
                duration INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (course_id) REFERENCES courses (id)
            )
        ''')
        
        # Enrollments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER,
                course_id INTEGER,
                enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active',
                progress REAL DEFAULT 0.0,
                completed_at TIMESTAMP,
                FOREIGN KEY (learner_id) REFERENCES users (id),
                FOREIGN KEY (course_id) REFERENCES courses (id),
                UNIQUE(learner_id, course_id)
            )
        ''')
        
        # Forums table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS forums (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER,
                title TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (course_id) REFERENCES courses (id)
            )
        ''')
        
        # Forum posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS forum_posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                forum_id INTEGER,
                user_id INTEGER,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                parent_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (forum_id) REFERENCES forums (id),
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (parent_id) REFERENCES forum_posts (id)
            )
        ''')
        
        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                type TEXT DEFAULT 'info',
                read_status BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Certificates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER,
                course_id INTEGER,
                certificate_url TEXT,
                issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                verification_code TEXT UNIQUE,
                FOREIGN KEY (learner_id) REFERENCES users (id),
                FOREIGN KEY (course_id) REFERENCES courses (id)
            )
        ''')
        
        # Course ratings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS course_ratings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER,
                course_id INTEGER,
                rating INTEGER CHECK (rating >= 1 AND rating <= 5),
                review TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (learner_id) REFERENCES users (id),
                FOREIGN KEY (course_id) REFERENCES courses (id),
                UNIQUE(learner_id, course_id)
            )
        ''')
        
        # Subscriptions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                plan_type TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_date TIMESTAMP,
                auto_renew BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insert sample data
        self.insert_sample_data()
    
    def insert_sample_data(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM topics")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        # Sample topics với tiếng Việt
        topics = [
            ('Gia đình', 'A1', 'Từ vựng cơ bản về gia đình'),
            ('Du lịch', 'A2', 'Từ vựng liên quan đến du lịch'),
            ('Kinh doanh', 'B1', 'Từ vựng tiếng Anh thương mại'),
            ('Công nghệ', 'B2', 'Thuật ngữ công nghệ thông tin'),
            ('Đồ ăn', 'A2', 'Từ vựng về thức ăn và đồ uống'),
            ('Sức khỏe', 'B1', 'Từ vựng y tế và sức khỏe'),
            ('Giáo dục', 'B1', 'Từ vựng về giáo dục và học tập'),
            ('Thể thao', 'A2', 'Từ vựng về các môn thể thao')
        ]
        
        cursor.executemany("INSERT INTO topics (name, level, description) VALUES (?, ?, ?)", topics)
        
        # Sample vocabularies với nhiều từ vựng tiếng Việt hơn
        vocabularies = [
            # Gia đình (Family)
            ('father', 'bố, cha', 'My father is a teacher.', '/ˈfɑːðər/', 1),
            ('mother', 'mẹ', 'My mother cooks delicious food.', '/ˈmʌðər/', 1),
            ('brother', 'anh trai, em trai', 'I have one brother.', '/ˈbrʌðər/', 1),
            ('sister', 'chị gái, em gái', 'My sister is younger than me.', '/ˈsɪstər/', 1),
            ('grandfather', 'ông nội, ông ngoại', 'My grandfather tells great stories.', '/ˈɡrænfɑːðər/', 1),
            ('grandmother', 'bà nội, bà ngoại', 'Grandmother makes the best cookies.', '/ˈɡrænmʌðər/', 1),
            ('uncle', 'chú, bác, cậu', 'My uncle lives in Canada.', '/ˈʌŋkəl/', 1),
            ('aunt', 'cô, dì, thím', 'Aunt Mary is coming for dinner.', '/ænt/', 1),
            ('cousin', 'anh em họ', 'My cousin and I are the same age.', '/ˈkʌzən/', 1),
            ('parents', 'bố mẹ', 'My parents are very supportive.', '/ˈperənts/', 1),
            
            # Du lịch (Travel)
            ('airport', 'sân bay', 'We arrived at the airport early.', '/ˈeərpɔːrt/', 2),
            ('hotel', 'khách sạn', 'The hotel was very comfortable.', '/hoʊˈtel/', 2),
            ('passport', 'hộ chiếu', 'Don\'t forget your passport.', '/ˈpæspɔːrt/', 2),
            ('ticket', 'vé', 'I bought a plane ticket online.', '/ˈtɪkɪt/', 2),
            ('luggage', 'hành lý', 'My luggage is too heavy.', '/ˈlʌɡɪdʒ/', 2),
            ('vacation', 'kỳ nghỉ', 'We had a wonderful vacation.', '/veɪˈkeɪʃən/', 2),
            ('tourist', 'khách du lịch', 'The city is full of tourists.', '/ˈtʊrɪst/', 2),
            ('guide', 'hướng dẫn viên', 'Our tour guide was very knowledgeable.', '/ɡaɪd/', 2),
            ('map', 'bản đồ', 'I need a map of the city.', '/mæp/', 2),
            ('restaurant', 'nhà hàng', 'Let\'s try that new restaurant.', '/ˈrestərɑːnt/', 2),
            
            # Kinh doanh (Business)
            ('meeting', 'cuộc họp', 'We have a meeting at 3 PM.', '/ˈmiːtɪŋ/', 3),
            ('office', 'văn phòng', 'I work in a modern office.', '/ˈɔːfɪs/', 3),
            ('manager', 'quản lý', 'The manager approved my request.', '/ˈmænɪdʒər/', 3),
            ('employee', 'nhân viên', 'Every employee gets health insurance.', '/ɪmˈplɔːiː/', 3),
            ('salary', 'lương', 'My salary increased this year.', '/ˈsæləri/', 3),
            ('contract', 'hợp đồng', 'Please sign the contract.', '/ˈkɑːntrækt/', 3),
            ('client', 'khách hàng', 'We need to satisfy our clients.', '/ˈklaɪənt/', 3),
            ('project', 'dự án', 'This project will take six months.', '/ˈprɑːdʒekt/', 3),
            ('deadline', 'hạn chót', 'The deadline is next Friday.', '/ˈdedlaɪn/', 3),
            ('presentation', 'bài thuyết trình', 'I have to give a presentation tomorrow.', '/ˌpriːzenˈteɪʃən/', 3),
            
            # Công nghệ (Technology)
            ('computer', 'máy tính', 'I use my computer every day.', '/kəmˈpjuːtər/', 4),
            ('internet', 'mạng internet', 'The internet connection is slow.', '/ˈɪntərnet/', 4),
            ('website', 'trang web', 'This website is very useful.', '/ˈwebsaɪt/', 4),
            ('software', 'phần mềm', 'We need to update the software.', '/ˈsɔːftwer/', 4),
            ('smartphone', 'điện thoại thông minh', 'My smartphone has many apps.', '/ˈsmɑːrtfoʊn/', 4),
            ('application', 'ứng dụng', 'Download this application.', '/ˌæplɪˈkeɪʃən/', 4),
            ('password', 'mật khẩu', 'Create a strong password.', '/ˈpæswərd/', 4),
            ('email', 'thư điện tử', 'Send me an email later.', '/ˈiːmeɪl/', 4),
            ('database', 'cơ sở dữ liệu', 'The database contains customer information.', '/ˈdeɪtəbeɪs/', 4),
            ('programming', 'lập trình', 'Programming requires logical thinking.', '/ˈproʊɡræmɪŋ/', 4),
            
            # Đồ ăn (Food)
            ('breakfast', 'bữa sáng', 'I have breakfast at 7 AM.', '/ˈbrekfəst/', 5),
            ('lunch', 'bữa trưa', 'Let\'s have lunch together.', '/lʌntʃ/', 5),
            ('dinner', 'bữa tối', 'Dinner is ready!', '/ˈdɪnər/', 5),
            ('rice', 'cơm, gạo', 'Rice is a staple food in Vietnam.', '/raɪs/', 5),
            ('bread', 'bánh mì', 'I bought fresh bread this morning.', '/bred/', 5),
            ('fruit', 'trái cây', 'Eat more fruit for vitamins.', '/fruːt/', 5),
            ('vegetable', 'rau củ', 'Vegetables are good for health.', '/ˈvedʒtəbəl/', 5),
            ('meat', 'thịt', 'This meat is very tender.', '/miːt/', 5),
            ('fish', 'cá', 'Fish is rich in protein.', '/fɪʃ/', 5),
            ('water', 'nước', 'Drink plenty of water daily.', '/ˈwɔːtər/', 5),
            
            # Sức khỏe (Health)
            ('doctor', 'bác sĩ', 'I need to see a doctor.', '/ˈdɑːktər/', 6),
            ('hospital', 'bệnh viện', 'The hospital is nearby.', '/ˈhɑːspɪtəl/', 6),
            ('medicine', 'thuốc', 'Take this medicine twice a day.', '/ˈmedɪsən/', 6),
            ('healthy', 'khỏe mạnh', 'Exercise keeps you healthy.', '/ˈhelθi/', 6),
            ('sick', 'ốm, bệnh', 'I feel sick today.', '/sɪk/', 6),
            ('pain', 'đau', 'I have a pain in my back.', '/peɪn/', 6),
            ('fever', 'sốt', 'The child has a high fever.', '/ˈfiːvər/', 6),
            ('headache', 'đau đầu', 'I have a terrible headache.', '/ˈhedeɪk/', 6),
            ('exercise', 'tập thể dục', 'Exercise is important for health.', '/ˈeksərsaɪz/', 6),
            ('vitamin', 'vitamin', 'Vitamin C boosts immunity.', '/ˈvaɪtəmɪn/', 6),
            
            # Giáo dục (Education)
            ('school', 'trường học', 'My school is very big.', '/skuːl/', 7),
            ('teacher', 'giáo viên', 'The teacher explains very well.', '/ˈtiːtʃər/', 7),
            ('student', 'học sinh, sinh viên', 'Every student should study hard.', '/ˈstuːdənt/', 7),
            ('book', 'sách', 'This book is very interesting.', '/bʊk/', 7),
            ('lesson', 'bài học', 'Today\'s lesson is about grammar.', '/ˈlesən/', 7),
            ('homework', 'bài tập về nhà', 'I finished my homework early.', '/ˈhoʊmwɜːrk/', 7),
            ('exam', 'kỳ thi', 'The exam is next week.', '/ɪɡˈzæm/', 7),
            ('grade', 'điểm số', 'I got a good grade on the test.', '/ɡreɪd/', 7),
            ('library', 'thư viện', 'I study in the library.', '/ˈlaɪbreri/', 7),
            ('knowledge', 'kiến thức', 'Knowledge is power.', '/ˈnɑːlɪdʒ/', 7),
            
            # Thể thao (Sports)
            ('football', 'bóng đá', 'Football is popular worldwide.', '/ˈfʊtbɔːl/', 8),
            ('basketball', 'bóng rổ', 'He plays basketball every weekend.', '/ˈbæskɪtbɔːl/', 8),
            ('swimming', 'bơi lội', 'Swimming is great exercise.', '/ˈswɪmɪŋ/', 8),
            ('running', 'chạy bộ', 'I go running every morning.', '/ˈrʌnɪŋ/', 8),
            ('tennis', 'quần vợt', 'Tennis requires good coordination.', '/ˈtenɪs/', 8),
            ('volleyball', 'bóng chuyền', 'Our team won the volleyball match.', '/ˈvɑːlibɔːl/', 8),
            ('badminton', 'cầu lông', 'Badminton is popular in Asia.', '/ˈbædmɪntən/', 8),
            ('cycling', 'đạp xe', 'Cycling is environmentally friendly.', '/ˈsaɪklɪŋ/', 8),
            ('gym', 'phòng tập gym', 'I work out at the gym.', '/dʒɪm/', 8),
            ('team', 'đội, nhóm', 'Our team practices every day.', '/tiːm/', 8)
        ]
        
        cursor.executemany("INSERT INTO vocabularies (word, meaning, example, pronunciation, topic_id) VALUES (?, ?, ?, ?, ?)", vocabularies)
        
        # Sample quizzes với câu hỏi tiếng Việt
        quizzes = [
            # Gia đình
            (1, 'Từ "father" có nghĩa là gì?', 'bố, cha', 'mẹ', 'anh trai', 'chị gái', 'A'),
            (1, 'Từ "sister" có nghĩa là gì?', 'bố', 'mẹ', 'anh trai', 'chị gái, em gái', 'D'),
            (1, 'Từ "grandfather" có nghĩa là gì?', 'ông nội, ông ngoại', 'bà nội, bà ngoại', 'chú, bác', 'cô, dì', 'A'),
            
            # Du lịch
            (2, 'Từ "airport" có nghĩa là gì?', 'khách sạn', 'sân bay', 'hộ chiếu', 'máy bay', 'B'),
            (2, 'Từ "hotel" có nghĩa là gì?', 'sân bay', 'khách sạn', 'nhà hàng', 'bản đồ', 'B'),
            (2, 'Từ "passport" có nghĩa là gì?', 'vé máy bay', 'hành lý', 'hộ chiếu', 'bản đồ', 'C'),
            
            # Kinh doanh
            (3, 'Từ "meeting" có nghĩa là gì?', 'cuộc họp', 'văn phòng', 'công ty', 'nhân viên', 'A'),
            (3, 'Từ "manager" có nghĩa là gì?', 'nhân viên', 'quản lý', 'khách hàng', 'dự án', 'B'),
            (3, 'Từ "salary" có nghĩa là gì?', 'hợp đồng', 'lương', 'dự án', 'hạn chót', 'B'),
            
            # Công nghệ
            (4, 'Từ "computer" có nghĩa là gì?', 'điện thoại', 'máy tính', 'internet', 'phần mềm', 'B'),
            (4, 'Từ "internet" có nghĩa là gì?', 'máy tính', 'mạng internet', 'trang web', 'ứng dụng', 'B'),
            (4, 'Từ "smartphone" có nghĩa là gì?', 'máy tính', 'điện thoại thông minh', 'phần mềm', 'mật khẩu', 'B'),
            
            # Đồ ăn
            (5, 'Từ "breakfast" có nghĩa là gì?', 'bữa sáng', 'bữa trưa', 'bữa tối', 'đồ ăn nhẹ', 'A'),
            (5, 'Từ "rice" có nghĩa là gì?', 'bánh mì', 'cơm, gạo', 'trái cây', 'rau củ', 'B'),
            (5, 'Từ "fruit" có nghĩa là gì?', 'rau củ', 'thịt', 'trái cây', 'cá', 'C'),
            
            # Sức khỏe
            (6, 'Từ "doctor" có nghĩa là gì?', 'bác sĩ', 'bệnh viện', 'thuốc', 'bệnh nhân', 'A'),
            (6, 'Từ "medicine" có nghĩa là gì?', 'bác sĩ', 'bệnh viện', 'thuốc', 'sức khỏe', 'C'),
            (6, 'Từ "healthy" có nghĩa là gì?', 'ốm', 'khỏe mạnh', 'đau', 'sốt', 'B'),
            
            # Giáo dục
            (7, 'Từ "school" có nghĩa là gì?', 'trường học', 'giáo viên', 'học sinh', 'sách', 'A'),
            (7, 'Từ "teacher" có nghĩa là gì?', 'học sinh', 'giáo viên', 'sách', 'bài học', 'B'),
            (7, 'Từ "homework" có nghĩa là gì?', 'bài học', 'kỳ thi', 'bài tập về nhà', 'thư viện', 'C'),
            
            # Thể thao
            (8, 'Từ "football" có nghĩa là gì?', 'bóng đá', 'bóng rổ', 'bơi lội', 'chạy bộ', 'A'),
            (8, 'Từ "swimming" có nghĩa là gì?', 'chạy bộ', 'quần vợt', 'bơi lội', 'đạp xe', 'C'),
            (8, 'Từ "gym" có nghĩa là gì?', 'đội nhóm', 'phòng tập gym', 'sân vận động', 'huấn luyện viên', 'B')
        ]
        
        cursor.executemany("INSERT INTO quizzes (topic_id, question, option_a, option_b, option_c, option_d, correct_answer) VALUES (?, ?, ?, ?, ?, ?, ?)", quizzes)
        
        # Create admin user
        admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
        cursor.execute("INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)", 
                      ('admin', 'admin@example.com', admin_password, 'admin'))
        
        # Create instructor user
        instructor_password = hashlib.sha256('instructor123'.encode()).hexdigest()
        cursor.execute("INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)", 
                      ('instructor', 'instructor@example.com', instructor_password, 'instructor'))
        
        instructor_id = cursor.lastrowid
        
        # Sample courses
        courses = [
            ('English for Beginners', 'Khóa học tiếng Anh cơ bản cho người mới bắt đầu', instructor_id, 0.00, 'A1', 'published'),
            ('Business English', 'Tiếng Anh thương mại cho môi trường công việc', instructor_id, 99.99, 'B1', 'published'),
            ('IELTS Preparation', 'Khóa luyện thi IELTS toàn diện', instructor_id, 199.99, 'B2', 'published'),
            ('English Grammar Mastery', 'Làm chủ ngữ pháp tiếng Anh', instructor_id, 79.99, 'A2', 'published'),
            ('Conversational English', 'Luyện nói tiếng Anh giao tiếp', instructor_id, 149.99, 'B1', 'published')
        ]
        
        for course in courses:
            cursor.execute("INSERT INTO courses (title, description, instructor_id, price, level, status) VALUES (?, ?, ?, ?, ?, ?)", course)
        
        # Sample lessons for first course
        course_id = 1
        lessons = [
            (course_id, 'Introduction to English', 'Welcome to English learning journey', '', '', 1, 600),
            (course_id, 'Basic Greetings', 'Learn how to greet people in English', '', '', 2, 900),
            (course_id, 'Numbers and Counting', 'Master English numbers 1-100', '', '', 3, 1200),
            (course_id, 'Days and Months', 'Learn days of the week and months', '', '', 4, 800),
            (course_id, 'Basic Conversations', 'Simple daily conversations', '', '', 5, 1500)
        ]
        
        cursor.executemany("INSERT INTO lessons (course_id, title, content, video_url, audio_url, order_index, duration) VALUES (?, ?, ?, ?, ?, ?, ?)", lessons)
        
        # Sample forum for first course
        cursor.execute("INSERT INTO forums (course_id, title, description) VALUES (?, ?, ?)", 
                      (1, 'General Discussion', 'Thảo luận chung về khóa học'))
        
        forum_id = cursor.lastrowid
        
        # Sample forum posts
        cursor.execute("INSERT INTO forum_posts (forum_id, user_id, title, content) VALUES (?, ?, ?, ?)", 
                      (forum_id, 1, 'Welcome to the course!', 'Chào mừng tất cả mọi người đến với khóa học!'))
        
        conn.commit()
        conn.close()

class User:
    def __init__(self, db):
        self.db = db
    
    def register(self, username, email, password):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                          (username, email, hashed_password))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return {'success': True, 'user_id': user_id}
        except sqlite3.IntegrityError:
            conn.close()
            return {'success': False, 'message': 'Tên đăng nhập hoặc email đã tồn tại'}
    
    def login(self, username, password):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute("SELECT id, username, email, role FROM users WHERE username = ? AND password = ?",
                      (username, hashed_password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            token = jwt.encode({
                'user_id': user[0],
                'username': user[1],
                'role': user[3],
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
            }, app.secret_key, algorithm='HS256')
            
            return {
                'success': True,
                'token': token,
                'user': {
                    'id': user[0],
                    'username': user[1],
                    'email': user[2],
                    'role': user[3]
                }
            }
        return {'success': False, 'message': 'Tên đăng nhập hoặc mật khẩu không đúng'}

class Topic:
    def __init__(self, db):
        self.db = db
    
    def get_all(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM topics")
        topics = cursor.fetchall()
        conn.close()
        
        return [{'id': t[0], 'name': t[1], 'level': t[2], 'description': t[3]} for t in topics]
    
    def get_by_id(self, topic_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM topics WHERE id = ?", (topic_id,))
        topic = cursor.fetchone()
        conn.close()
        
        if topic:
            return {'id': topic[0], 'name': topic[1], 'level': topic[2], 'description': topic[3]}
        return None

class Vocabulary:
    def __init__(self, db):
        self.db = db
    
    def get_by_topic(self, topic_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vocabularies WHERE topic_id = ?", (topic_id,))
        vocabularies = cursor.fetchall()
        conn.close()
        
        return [{
            'id': v[0],
            'word': v[1],
            'meaning': v[2],
            'example': v[3],
            'pronunciation': v[4],
            'topic_id': v[5]
        } for v in vocabularies]

class Quiz:
    def __init__(self, db):
        self.db = db
    
    def get_by_topic(self, topic_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM quizzes WHERE topic_id = ?", (topic_id,))
        quizzes = cursor.fetchall()
        conn.close()
        
        return [{
            'id': q[0],
            'topic_id': q[1],
            'question': q[2],
            'options': {
                'A': q[3],
                'B': q[4],
                'C': q[5],
                'D': q[6]
            },
            'correct_answer': q[7]
        } for q in quizzes]
    
    def submit_result(self, user_id, quiz_results):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        total_questions = len(quiz_results)
        correct_answers = sum(1 for result in quiz_results if result['is_correct'])
        score = (correct_answers / total_questions) * 100
        
        quiz_id_to_save = quiz_results[0]['quiz_id'] if quiz_results else 0
        
        cursor.execute("INSERT INTO results (user_id, quiz_id, score, total_questions) VALUES (?, ?, ?, ?)",
                      (user_id, quiz_id_to_save, score, total_questions))
        
        conn.commit()
        conn.close()
        
        return {'score': score, 'correct': correct_answers, 'total': total_questions}

class Course:
    def __init__(self, db):
        self.db = db
    
    def get_all(self, status='published'):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.*, u.username as instructor_name 
            FROM courses c 
            LEFT JOIN users u ON c.instructor_id = u.id 
            WHERE c.status = ?
            ORDER BY c.created_at DESC
        """, (status,))
        courses = cursor.fetchall()
        conn.close()
        
        return [{
            'id': c[0], 'title': c[1], 'description': c[2], 'instructor_id': c[3],
            'price': c[4], 'level': c[5], 'thumbnail': c[6], 'status': c[7],
            'instructor_name': c[10] if len(c) > 10 else 'Unknown'
        } for c in courses]
    
    def get_by_id(self, course_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.*, u.username as instructor_name 
            FROM courses c 
            LEFT JOIN users u ON c.instructor_id = u.id 
            WHERE c.id = ?
        """, (course_id,))
        course = cursor.fetchone()
        conn.close()
        
        if course:
            return {
                'id': course[0], 'title': course[1], 'description': course[2], 
                'instructor_id': course[3], 'price': course[4], 'level': course[5],
                'thumbnail': course[6], 'status': course[7], 
                'instructor_name': course[10] if len(course) > 10 else 'Unknown'
            }
        return None
    
    def create(self, data, instructor_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO courses (title, description, instructor_id, price, level, status) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, (data['title'], data['description'], instructor_id, 
              data.get('price', 0), data['level'], data.get('status', 'draft')))
        course_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return course_id
    
    def enroll_student(self, course_id, student_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO enrollments (learner_id, course_id) VALUES (?, ?)
            """, (student_id, course_id))
            conn.commit()
            conn.close()
            return {'success': True}
        except sqlite3.IntegrityError:
            conn.close()
            return {'success': False, 'message': 'Đã đăng ký khóa học này'}

class Lesson:
    def __init__(self, db):
        self.db = db
    
    def get_by_course(self, course_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM lessons WHERE course_id = ? ORDER BY order_index
        """, (course_id,))
        lessons = cursor.fetchall()
        conn.close()
        
        return [{
            'id': l[0], 'course_id': l[1], 'title': l[2], 'content': l[3],
            'video_url': l[4], 'audio_url': l[5], 'order_index': l[6], 
            'duration': l[7]
        } for l in lessons]

class Forum:
    def __init__(self, db):
        self.db = db
    
    def get_by_course(self, course_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM forums WHERE course_id = ?", (course_id,))
        forums = cursor.fetchall()
        conn.close()
        
        return [{'id': f[0], 'course_id': f[1], 'title': f[2], 'description': f[3]} for f in forums]
    
    def get_posts(self, forum_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT fp.*, u.username 
            FROM forum_posts fp 
            JOIN users u ON fp.user_id = u.id 
            WHERE fp.forum_id = ? 
            ORDER BY fp.created_at DESC
        """, (forum_id,))
        posts = cursor.fetchall()
        conn.close()
        
        return [{
            'id': p[0], 'forum_id': p[1], 'user_id': p[2], 'title': p[3],
            'content': p[4], 'parent_id': p[5], 'created_at': p[6], 'username': p[7]
        } for p in posts]

class Notification:
    def __init__(self, db):
        self.db = db
    
    def create(self, user_id, title, message, type='info'):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO notifications (user_id, title, message, type) VALUES (?, ?, ?, ?)
        """, (user_id, title, message, type))
        conn.commit()
        conn.close()
    
    def get_by_user(self, user_id, limit=20):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM notifications WHERE user_id = ? 
            ORDER BY created_at DESC LIMIT ?
        """, (user_id, limit))
        notifications = cursor.fetchall()
        conn.close()
        
        return [{
            'id': n[0], 'title': n[2], 'message': n[3], 'type': n[4],
            'read_status': n[5], 'created_at': n[6]
        } for n in notifications]

# Initialize database and models
db = Database()
user_model = User(db)
topic_model = Topic(db)
vocabulary_model = Vocabulary(db)
quiz_model = Quiz(db)
course_model = Course(db)
lesson_model = Lesson(db)
forum_model = Forum(db)
notification_model = Notification(db)

# Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Thiếu token xác thực'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, app.secret_key, algorithms=['HS256'])
            current_user = data
        except:
            return jsonify({'message': 'Token không hợp lệ'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    result = user_model.register(data['username'], data['email'], data['password'])
    return jsonify(result)

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    result = user_model.login(data['username'], data['password'])
    return jsonify(result)

@app.route('/api/topics', methods=['GET'])
def get_topics():
    topics = topic_model.get_all()
    return jsonify(topics)

@app.route('/api/topics/<int:topic_id>/vocabularies', methods=['GET'])
def get_vocabularies(topic_id):
    vocabularies = vocabulary_model.get_by_topic(topic_id)
    return jsonify(vocabularies)

@app.route('/api/topics/<int:topic_id>/quiz', methods=['GET'])
def get_quiz(topic_id):
    quiz_questions = quiz_model.get_by_topic(topic_id)
    return jsonify(quiz_questions)

@app.route('/api/quiz/submit', methods=['POST'])
@token_required
def submit_quiz(current_user):
    data = request.get_json()
    result = quiz_model.submit_result(current_user['user_id'], data['results'])
    return jsonify(result)

@app.route('/api/progress', methods=['GET'])
@token_required
def get_progress(current_user):
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Get user's learning statistics
    cursor.execute("""
        SELECT 
            COUNT(DISTINCT p.vocab_id) as learned_words,
            AVG(r.score) as avg_score,
            COUNT(DISTINCT r.id) as quizzes_taken
        FROM progress p
        LEFT JOIN results r ON r.user_id = p.user_id
        WHERE p.user_id = ?
    """, (current_user['user_id'],))
    
    stats = cursor.fetchone()
    conn.close()
    
    return jsonify({
        'learned_words': stats[0] or 0,
        'average_score': round(stats[1] or 0, 2),
        'quizzes_taken': stats[2] or 0
    })

# Course Routes
@app.route('/api/courses', methods=['GET'])
def get_courses():
    courses = course_model.get_all()
    return jsonify(courses)

@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    course = course_model.get_by_id(course_id)
    if course:
        return jsonify(course)
    return jsonify({'message': 'Không tìm thấy khóa học'}), 404

@app.route('/api/courses', methods=['POST'])
@token_required
def create_course(current_user):
    if current_user['role'] not in ['instructor', 'admin']:
        return jsonify({'message': 'Bạn không có quyền tạo khóa học'}), 403
    
    data = request.get_json()
    course_id = course_model.create(data, current_user['user_id'])
    return jsonify({'success': True, 'course_id': course_id})

@app.route('/api/courses/<int:course_id>/enroll', methods=['POST'])
@token_required
def enroll_course(current_user, course_id):
    result = course_model.enroll_student(course_id, current_user['user_id'])
    if result['success']:
        # Create notification
        notification_model.create(
            current_user['user_id'], 
            'Đăng ký khóa học thành công', 
            f'Bạn đã đăng ký thành công khóa học #{course_id}',
            'success'
        )
    return jsonify(result)

@app.route('/api/courses/<int:course_id>/lessons', methods=['GET'])
def get_course_lessons(course_id):
    lessons = lesson_model.get_by_course(course_id)
    return jsonify(lessons)

# Forum Routes
@app.route('/api/courses/<int:course_id>/forums', methods=['GET'])
def get_course_forums(course_id):
    forums = forum_model.get_by_course(course_id)
    return jsonify(forums)

@app.route('/api/forums/<int:forum_id>/posts', methods=['GET'])
def get_forum_posts(forum_id):
    posts = forum_model.get_posts(forum_id)
    return jsonify(posts)

@app.route('/api/forums/<int:forum_id>/posts', methods=['POST'])
@token_required
def create_forum_post(current_user, forum_id):
    data = request.get_json()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO forum_posts (forum_id, user_id, title, content, parent_id) 
        VALUES (?, ?, ?, ?, ?)
    """, (forum_id, current_user['user_id'], data['title'], 
          data['content'], data.get('parent_id')))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

# Notification Routes
@app.route('/api/notifications', methods=['GET'])
@token_required
def get_notifications(current_user):
    notifications = notification_model.get_by_user(current_user['user_id'])
    return jsonify(notifications)

@app.route('/api/notifications/<int:notification_id>/read', methods=['POST'])
@token_required
def mark_notification_read(current_user, notification_id):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE notifications SET read_status = TRUE 
        WHERE id = ? AND user_id = ?
    """, (notification_id, current_user['user_id']))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

# Admin Routes
@app.route('/api/admin/users', methods=['GET'])
@token_required
def get_all_users(current_user):
    if current_user['role'] != 'admin':
        return jsonify({'message': 'Không có quyền truy cập'}), 403
    
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, role, created_at FROM users")
    users = cursor.fetchall()
    conn.close()
    
    return jsonify([{
        'id': u[0], 'username': u[1], 'email': u[2], 
        'role': u[3], 'created_at': u[4]
    } for u in users])

@app.route('/api/admin/stats', methods=['GET'])
@token_required
def get_admin_stats(current_user):
    if current_user['role'] != 'admin':
        return jsonify({'message': 'Không có quyền truy cập'}), 403
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM courses")
    total_courses = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM enrollments")
    total_enrollments = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_users': total_users,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
