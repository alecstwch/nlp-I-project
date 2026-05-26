"""from sanic import Sanic
from sanic import response
from sanic_jinja2 import SanicJinja2"""
from flask import Flask, request, jsonify
import mysql.connector
from sanic_jinja2 import SanicJinja2


bazaDate= mysql.connector.connect(
  host="mysql",
  user="irina",
  password="irina",
  database="go_auth_test"
)

conexiune=bazaDate.cursor()
print("S-a connectat.")
app = Flask(__name__, static_folder="static")

           
           
jinja = SanicJinja2(app, pkg_name="main")
def afisUtilizatori():
	comanda ="select username, is_admin, topic, rw from test_user, test_acl where test_users.id=test_acl.test_user_id";
	conexiune.execute(comanda)
	print(conexiune.rowcount)
	utiliz=conexiune.fetchall()
	return utiliz
	

@app.route("/")
async def index(request):
	return jinja.render("pagini/index.html", request, title="Administrare")




@app.route("/inregistrare_utiliz", methods =['POST']) 
def on_post(request): 
	try: 
		print(request.json)
		print(request.form)
		comanda="INSERT INTO test_user (username, password_hash, is_admin) VALUES (%s, %s, %s)"
		parametri=(False)
		conexiune.execute(comanda,parametri)
		bazaDate.commit()
		return jinja.render("pagini/index.html", request, title="Administrare", raspuns="Date introduse",utilizatori=afisUtiliz())
	except Exception as ex: 
		print(str(ex))
 
 
 
if __name__ == "__main__":
	app.run(host="0.0.0.0", port=8070, debug=True)

