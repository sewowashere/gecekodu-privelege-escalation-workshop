# sanki önceden insanlar kayıt olmuş gibi database i dolduruyoruz 

from app import app, db, User

with app.app_context():
	db.create_all()

	if not User.query.filter_by(username='normal_user').first():
		user1=User(username='normal_user',password='password123',user_type=0)
		db.session.add(user1)

	if not User.query.filter_by(username='another_player').first():
		user2=User(username='another_player',password='password456',user_type=0)
		db.session.add(user2)

	db.session.commit()
	print("Database basariyla olusturuldu.")