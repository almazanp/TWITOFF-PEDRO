from flask import Flask, render_template, request
from .models import DB, User, Tweet
from .not_twitter import add_or_update_user
from .predict import predict_user


def create_app():

    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    DB.init_app(app)

    @app.route('/')
    def root():
        return render_template('base.html', title='Home', users=User.query.all())

    #@app.route('/populate')
    #def populate():
    #    add_or_update_user('elonmusk')
    #    add_or_update_user('NASA')
    #    return render_template('base.html', title='Populate')

    @app.route('/update')
    def update():
        users = User.query.all()
        usernames = [user.username for user in users]
        for username in usernames:
            add_or_update_user(username)
        return render_template('base.html', title='Update Users')

    @app.route('/reset')
    def reset():

        # resetting the database
        DB.drop_all()
        DB.create_all()

        #create some fake tweets and users
        # ryan = User(id=1, username='ryanallred')
        # julian = User(id=2, username='julian')

        # tweet1 = Tweet(id=1, text='this is Ryan\'s tweet', user=ryan)
        # tweet2 = Tweet(id=2, text='this is Julian\'s tweet', user=julian)

        # DB.session.add(ryan)
        # DB.session.add(julian)
        # DB.session.add(tweet1)
        # DB.session.add(tweet2)

        # DB.session.commit()


        return render_template('base.html', title='Reset Database')

    @app.route('/user', methods=['POST'])
    @app.route('/user/<name>', methods=['GET'])
    def user(name=None, message=''):
        name = name or request.values['user_name']
        try:
            if request.method == 'POST':
                add_or_update_user(name)
                message = f"User {name} was successfully added."

            tweets = User.query.filter(User.username == name).one().tweets

        except Exception as e:
            message = f"Error adding {name}: {e}"
            tweets=[]

        return render_template('user.html', title=name, tweets=tweets, message=message)

    @app.route('/compare', methods=['POST'])
    def compare():
        user0, user1 = sorted([request.values['user0'], request.values['user1']])

        if user0 == user1:
            message = 'Cannot compare users to themnselves!'
        else:
            prediction = predict_user(user0, user1, request.values['tweet_text'])
            message = '"{request.values[tweet_text]}" is more likely to be said by {} than {}'.format(request.values['tweet_text'],
                                                                                                      user1 if prediction else user0,
                                                                                                      user 0 if prediction else user1)

    return app
