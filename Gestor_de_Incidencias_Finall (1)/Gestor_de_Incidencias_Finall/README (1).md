# Gestor d'Incidències

Aplicació d'escriptori per gestionar incidències, desenvolupada amb Python i PySide6.

Projecte del mòdul 0488 · Desenvolupament d'Interfícies (CFGS DAM, BemenFP).  
Docent: Llorenç Huguet.

**Membres del grup:** Iker González Martínez, Nahomy Michelle Martínez Torrez, Piero Asaf Arenas Monteza, Thiago Prieto Calvo i Victor Josué Sol Quiñónez.

## Sobre el projecte

El projecte s'ha desenvolupat en dues parts diferents que hem anat treballant en paral·lel. Una part s'ha centrat en el funcionament de les incidències i l'altra en la finestra principal i el disseny de l'aplicació.

Al final, hem ajuntat les dues parts perquè funcionin com una sola aplicació i utilitzin les mateixes dades.

- **Part d'Incidències (Thiago i Victor):** funcionament de les incidències, gestió de les dades, formulari, component d'estat i proves.
- **Part Main (Piero i Michelle):** finestra principal, disseny visual i adaptació del prototip «Prova» a l'aplicació.

El resultat és una aplicació que utilitza la finestra dissenyada a Prova i la connecta amb el sistema de gestió d'incidències. Totes les dades es guarden en un únic fitxer JSON.

---

## Índex

1. Com executar el projecte
2. Punt de partida
3. Part d'Incidències (Thiago i Victor)
4. Part Main (Piero i Michelle)
5. Integració de les dues parts
6. Estat de les millores del disseny
7. Tecnologies i funcionament del projecte
8. Estructura de carpetes
9. Proves realitzades
10. Millores pendents
11. Cerca avançada d'incidències

---

## 1. Com executar el projecte

Per executar l'aplicació des de Windows amb PowerShell, primer cal situar-se a la carpeta principal del projecte i executar aquestes ordres:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m gestor_incidencies
```

També es pot iniciar amb:

```powershell
python -m gestor_incidencies.main
```

Les dades de les incidències es guarden a:

`gestor_incidencies/data/incidents.json`

La primera vegada que s'obre l'aplicació, es crea el fitxer amb tres incidències d'exemple que es troben a `gestor_incidencies/resources/incidents_seed.json`.

## 2. Punt de partida

Per començar vam utilitzar el projecte base que ens van proporcionar al curs (`GI_CodiBase.zip`), situat a `docs/INTERFICES/`.

Aquest projecte ja incloïa algunes parts preparades:

- Les classes de dades `Incident`, `Priority`, `Status` i `IncidentFilters`.
- El sistema per guardar i recuperar les dades en format JSON.
- El servei per gestionar les incidències.
- La taula que mostra les incidències a la interfície.
- Una finestra principal construïda directament amb codi Python.
- Un formulari d'incidències fet amb `QFormLayout`.
- El component reutilitzable `BadgeEstatIncidencia`, amb les seves proves.

A partir d'aquesta base, cada part del grup va anar fent els canvis que tenia assignats. A continuació expliquem què hem modificat i què hem afegit.

---

## 3. Part d'Incidències (Thiago i Victor)

Aquesta part es va treballar principalment dins del projecte `gestor_incidencies`. Ens vam centrar en el funcionament intern de l'aplicació i en la gestió de les dades.

### 3.1 Canvis realitzats

| # | Canvi | Fitxers | Explicació |
|---|---|---|---|
| 1 | Formulari amb Qt Designer | `ui/incident_dialog.ui`, `ui/ui_incident_dialog.py`, `ui/dialogs.py` | Vam substituir el formulari que estava fet directament amb codi per un formulari dissenyat amb Qt Designer. Així podem modificar-ne l'aspecte sense haver de canviar tota la lògica. |
| 2 | Disseny de la finestra principal | `ui/main_window.ui`, `ui/ui_mainwindow.py` | Vam preparar també una finestra amb Qt Designer, amb la mida i els elements de la interfície. |
| 3 | Prioritat en format text o enum | `services.py` | Vam adaptar la creació d'incidències perquè accepti tant valors com `"alta"` com valors de tipus `Priority.HIGH`. |
| 4 | Estat inicial de les incidències | `services.py` | Les incidències noves es creen amb l'estat `OPEN` per defecte. |
| 5 | Organització de les rutes | `app.py` | Vam modificar `project_root()` perquè el projecte pugui trobar els fitxers necessaris dins de la seva pròpia carpeta. |
| 6 | Inici de l'aplicació | `main.py` | Vam adaptar el fitxer perquè es pugui executar tant com a mòdul com directament amb Python. |
| 7 | Organització de les proves | `tests/`, `pytest.ini` | Vam posar les proves dins del paquet `gestor_incidencies/tests/` i vam ajustar els imports perquè es puguin executar correctament. |
| 8 | Nova prova del servei | `tests/test_services.py` | Vam afegir una prova per comprovar que la prioritat en format text es converteix correctament i que les incidències noves comencen obertes. |
| 9 | Incidències d'exemple | `data/incidents.json` | Vam preparar tres incidències inicials (`INC-0001`, `INC-0002` i `INC-0003`) amb estats diferents per poder provar l'aplicació. |

**Algunes coses que cal tenir en compte:**

- La finestra `main_window.ui` es va preparar amb Qt Designer i es va generar el fitxer `ui_mainwindow.py`, però la finestra d'aquesta primera versió continuava construint-se des de `main_window.py`. Per tant, aquest disseny no estava connectat a la finestra que s'executava.
- El fitxer `ui/incident_dialog.py` és una còpia del contingut de `ui_incident_dialog.py`. El fitxer que s'utilitza és `ui_incident_dialog.py`.

### 3.2 Funcionament de la finestra d'Incidències

Abans de fer la integració amb la finestra de Prova, teníem una versió que permetia gestionar les incidències des d'una finestra construïda amb Python.

Les opcions que tenia eren:

- **Nova:** obrir el formulari per crear una incidència.
- **Editar:** modificar una incidència existent.
- **Tancar:** canviar l'estat d'una incidència.
- **Eliminar:** eliminar una incidència després de confirmar-ho.
- **Actualitzar:** tornar a carregar les dades.

També incorporava:

- Un cercador per títol, descripció, categoria i etiquetes.
- Filtres per estat i prioritat.
- Una taula amb l'ID, títol, categoria, prioritat, estat, responsable i venciment.
- Un panell de detall a la dreta per consultar la incidència seleccionada.
- La possibilitat d'editar una incidència fent doble clic sobre una fila.
- Un avís quan s'intenta guardar una incidència sense títol.
- Una confirmació abans d'eliminar una incidència.
- Una barra inferior que mostra el nombre d'incidències visibles.

Aquesta versió ens va servir per comprovar que el sistema de gestió funcionava abans de connectar-lo amb la nova finestra principal.

### 3.3 Component BadgeEstatIncidencia

Aquest component ja formava part del projecte base i l'hem mantingut dins del projecte.

Serveix per mostrar l'estat d'una incidència mitjançant una etiqueta que hereta de `QLabel`.

Té quatre estats:

- **Oberta:** blau.
- **En procés:** taronja.
- **Bloquejada:** vermell.
- **Tancada:** verd.

També incorpora:

- `get_estat()` per consultar l'estat actual.
- `set_estat()` per modificar-lo.
- `ValueError` quan s'intenta establir un estat que no és vàlid.
- El senyal `estat_canviat` quan es modifica l'estat.
- El senyal `clicat` quan es fa clic sobre el component.
- Una propietat dinàmica `estat`, un tooltip i el seu propi estil.

Hem mantingut les proves d'aquest component per comprovar que continua funcionant correctament.

---

## 4. Part Main (Piero i Michelle)

Aquesta part es va centrar en la finestra principal de l'aplicació i en el seu aspecte visual.

Es va partir del prototip «Prova» i del document de disseny, on estaven definits els wireframes, la distribució dels elements i els colors que havia de tenir la interfície.

### 4.1 Canvis realitzats

| # | Canvi | Fitxers | Explicació |
|---|---|---|---|
| 1 | Nova finestra principal | `ui/prova.ui`, `ui/ui_prova.py` | Es va crear la finestra amb Qt Designer, amb tres botons a la part superior, la taula d'incidències, el menú Arxiu i la barra d'estat. |
| 2 | Full d'estil | `ui/prova.qss` | Es va crear un fitxer QSS per aplicar els colors i els estils del document de disseny. |
| 3 | Adaptació de la finestra | `ui/main_window.py` | Es va modificar la finestra perquè utilitzés el disseny de Prova en lloc de construir tots els elements directament amb Python. |
| 4 | Botons principals | `ui/main_window.py`, `ui/prova.qss` | Es van preparar els botons «Nueva incidencia», «Editar incidencia» i «Eliminar incidencia», amb els noms `btnNueva`, `btnEditar` i `btnEliminar`. |
| 5 | Millores de la taula | `ui/main_window.py` | Es va configurar la selecció de files, les files alternades i les columnes perquè s'adaptin a l'espai disponible. També es va desactivar l'edició directa de les cel·les. |
| 6 | Missatges de confirmació | `ui/main_window.py` | Es va afegir un missatge quan es crea una incidència i una confirmació abans d'eliminar-la. |
| 7 | Estat inicial | `ui/main_window.py` | Com que el servei crea les incidències com a obertes, es va afegir un canvi d'estat posterior quan l'usuari selecciona un altre estat al formulari. |
| 8 | Gestió d'errors | `ui/main_window.py` | Es van afegir avisos per controlar errors de validació i valors incorrectes. |
| 9 | Barra inferior | `ui/main_window.py` | Es mostra el nombre d'incidències registrades. |
| 10 | Fitxer d'inici | `__main__.py` | Es va preparar perquè es pugui iniciar el projecte amb `python -m gestor_incidencies`. |
| 11 | Organització del projecte | Arrel del projecte | Es van afegir els fitxers de configuració de VS Code, `.gitignore`, `requirements.txt`, `requirements-dev.txt` i `pytest.ini`. |
| 12 | Documentació del disseny | `docs/INTERFICES/` | Es van guardar els documents de disseny i les quatre captures de la interfície a `GI_Capturas.pptx`. |

### 4.2 Colors i aspecte de l'aplicació

Per donar un aspecte més uniforme a la finestra, es va preparar el fitxer `prova.qss` amb els colors del document de disseny.

| Element | Color | Utilització |
|---|---|---|
| Fons general | `#F5F7FA` | Finestra i diàlegs. |
| Superfície | `#FFFFFF` | Botons, taula, camps i menús. |
| Text principal | `#1D1D1F` | Textos generals. |
| Text secundari | `#4D4D4D` | Subtítols i barra inferior. |
| Acció principal | `#1A73E8` | Botó de nova incidència i camps seleccionats. |
| Acció de perill | `#C5221F` | Botó d'eliminar. |
| Selecció | `#DCE8FB` | Fila seleccionada de la taula. |
| Capçalera | `#263B50` | Capçalera de la taula. |

També es van definir altres detalls visuals:

- Tipografia Segoe UI de 10 punts.
- Botons amb vores arrodonides.
- Efectes quan es passa el ratolí per sobre o es prem un botó.
- Camps que canvien la vora a color blau quan estan seleccionats.
- Estil per als desplegables, menús, calendari i barra d'estat.

Hi ha alguns estils preparats per a elements del prototip de Figma que encara no s'utilitzen al formulari actual. Per exemple, els selectors `QDateEdit`, `QRadioButton`, `#guardar`, `#estadoAbierto`, `#tituloFormulario` i `#subtituloFormulario`.

### 4.3 Com funciona la finestra principal

La finestra final utilitza els elements dissenyats amb Qt Designer i els connecta amb les funcions del sistema d'incidències.

El funcionament general és aquest:

```text
MainWindow
 ├─ Ui_MainWindow: carrega el disseny de prova.ui
 ├─ IncidentTableModel: mostra les dades a la taula
 ├─ Botons: crear, editar i eliminar incidències
 ├─ Menú Arxiu: actualitzar les dades o tancar
 └─ prova.qss: aplica els estils de la interfície
```

Quan l'usuari fa alguna acció, la finestra crida el servei corresponent i després actualitza la taula amb `refresh()`. D'aquesta manera, els canvis es mostren a la interfície.

---

## 5. Integració de les dues parts

Una de les parts importants del projecte va ser ajuntar els dos treballs perquè funcionessin com una única aplicació.

Abans de fer-ho, teníem dues versions:

- Una amb el sistema de gestió d'incidències, els formularis, les dades i les proves.
- Una altra amb la finestra principal de Prova i el seu disseny visual.

Durant la integració vam aprofitar les parts que ja funcionaven i vam connectar la finestra principal amb el sistema de gestió.

Finalment, el projecte va quedar organitzat de la manera següent:

- De la part d'Incidències vam mantenir `models.py`, `repository.py`, `services.py`, `qt_models.py`, el formulari `IncidentDialog`, el component `BadgeEstatIncidencia`, les proves i les dades.
- De la part Main vam utilitzar la finestra de Prova (`prova.ui` i `ui_prova.py`), el full d'estil `prova.qss` i la seva estructura.
- Vam adaptar `main_window.py` perquè la finestra de Prova pogués utilitzar les funcions del servei d'incidències.
- Vam deixar les dades centralitzades a `gestor_incidencies/data/incidents.json`.
- Vam organitzar els fitxers en una mateixa carpeta i vam afegir la documentació de la integració a `ui/INTEGRACION_PROVA.md`.

Per tant, a la versió final no tenim dues aplicacions separades ni dues bases de dades. Tot funciona des d'un mateix projecte.

**El recorregut de les dades és el següent:**

```text
Finestra principal (Prova)
          |
          v
   IncidentService
          |
          v
JsonIncidentRepository
          |
          v
     incidents.json
```

La finestra principal s'encarrega de mostrar les dades i recollir les accions de l'usuari. El servei gestiona les operacions i el repositori s'encarrega de guardar les dades al fitxer JSON.

---

## 6. Estat de les millores del disseny

En el document de disseny es van definir diferents millores i elements que havia de tenir l'aplicació. No tots s'han pogut incorporar a la versió final.

A continuació indiquem què hem aconseguit i què encara falta.

### 6.1 Millores que s'han fet

| Element | Com està implementat |
|---|---|
| Crear una incidència | Botó «Nueva incidencia» que obre el formulari. |
| Generar identificadors | El sistema genera IDs com `INC-0001`, `INC-0002`... |
| Estat inicial | Les incidències noves comencen com a obertes. |
| Consultar incidències | Es mostren en una `QTableView`. |
| Editar incidències | Es poden modificar des del botó d'edició. |
| Eliminar incidències | Es demana confirmació abans d'eliminar-les. |
| Botons amb diferents colors | El botó principal és blau, el secundari té una vora i el d'eliminar és vermell. |
| Paleta de colors | S'ha aplicat mitjançant `prova.qss`. |
| Distribució de la interfície | S'han ajustat els marges, els botons i la taula. |
| Estat amb color i text | El component `BadgeEstatIncidencia` mostra tant el color com el nom de l'estat. |
| Missatge en crear | Es mostra «Incidencia creada». |
| Validació del títol | No es desa una incidència si el títol està buit. |
| Guardar les dades | Les dades es guarden en un fitxer JSON. |
| Cerca i filtres | Funcionen a la primera finestra d'Incidències. |
| Panell de detall | Estava implementat a la primera versió. |
| Tancar incidències | Es pot fer amb `close_incident` a la primera versió. |
| Documentació | S'han preparat els documents de disseny i les captures. |

### 6.2 Millores que s'han fet parcialment

| Element | Estat actual |
|---|---|
| Cercador i filtres | Resolt: la finestra final incorpora el panell de «Búsqueda avanzada» (vegeu l'apartat 11). |
| Panell de detall | Funcionava a la primera versió, però a la final es consulten les dades mitjançant l'edició. |
| Formulari | Té els camps necessaris, però encara utilitza camps de text i llistes en lloc d'alguns controls previstos al disseny. |
| Missatges | Hi ha missatges de creació, errors i eliminació, però alguns textos estan en castellà i no coincideixen exactament amb el catàleg català. |
| Prioritat | Es mostra com a text a la taula, però falten els colors i les icones. |
| Barra superior | Hi ha l'opció Nova, però no s'ha incorporat Configuració. L'actualització es fa des del menú Arxiu. |
| Colors dels estats | El component té colors propis, però no coincideixen exactament amb els definits al document de disseny. |

### 6.3 Millores que encara no s'han fet

- Afegir una pantalla d'inici de sessió amb usuari i contrasenya.
- Incorporar el perfil d'usuari i l'opció de tancar sessió.
- Afegir notificacions per a les incidències.
- ~~Crear un panell de filtres independent amb les opcions Aplicar, Netejar i Cancel·lar.~~ Fet: apartat 11 (botons «Buscar» i «Limpiar filtros»).
- Afegir filtres a les capçaleres de les columnes de la taula.
- Permetre canviar l'estat directament amb botons de confirmar i cancel·lar.
- Marcar els camps obligatoris amb un asterisc i mostrar els errors al costat del camp.
- ~~Afegir un missatge quan no hi ha incidències que coincideixin amb els filtres.~~ Fet: apartat 11.
- Mostrar un missatge quan s'actualitza l'estat d'una incidència.
- Incorporar icones als estats i a les prioritats.
- Aplicar els colors definitius del document de disseny, incloent-hi el verd de navegació `#12A594` i els colors de prioritat.
- Fer la prova d'usabilitat amb les tres tasques que s'havien preparat: cercar `INC-012`, canviar l'estat i intentar crear una incidència sense títol.
- Revisar els estats i les prioritats, ja que el codi té quatre opcions de cada tipus (`Bloquejada` i `Crítica` incloses), mentre que el document de disseny en defineix tres.

---

## 7. Tecnologies i funcionament del projecte

En aquesta part expliquem les tecnologies que hem utilitzat i com estan organitzats els diferents fitxers.

### 7.1 Organització del codi

Hem separat el projecte en diferents fitxers perquè cada part tingui una funció concreta.

| Part | Fitxer | Funció |
|---|---|---|
| Models | `models.py` | Conté la classe `Incident`, els enums `Priority` i `Status` i els filtres `IncidentFilters`. |
| Repositori | `repository.py` | S'encarrega de llegir i guardar les incidències al fitxer JSON. També genera els identificadors. |
| Servei | `services.py` | Gestiona les operacions, les validacions, els filtres i els canvis d'estat. |
| Model de taula | `qt_models.py` | Permet mostrar les incidències a la taula de Qt. |
| Interfície | `ui/` | Conté les finestres, els formularis i els components visuals. |
| Inici | `app.py`, `main.py`, `__main__.py` | Prepara i inicia l'aplicació. |

Aquesta separació ens ha anat bé durant la integració, ja que hem pogut canviar la finestra principal sense haver de modificar tot el sistema que gestiona les incidències.

### 7.2 Qt Designer i pyside6-uic

Per dissenyar les finestres hem utilitzat **Qt Designer**. Aquesta eina permet crear la interfície visualment i guardar-la en fitxers `.ui`.

Després, aquests fitxers es converteixen a Python amb `pyside6-uic`.

Les ordres que s'utilitzen són:

```powershell
pyside6-uic gestor_incidencies/ui/prova.ui -o gestor_incidencies/ui/ui_prova.py

pyside6-uic gestor_incidencies/ui/incident_dialog.ui -o gestor_incidencies/ui/ui_incident_dialog.py
```

Així podem modificar el disseny des de Qt Designer i tornar a generar els fitxers Python quan calgui.

Al projecte utilitzem dues maneres de treballar amb les classes generades:

- **Composició:** a la finestra principal es crea `self.ui = Ui_MainWindow()` i es carrega amb `self.ui.setupUi(self)`.
- **Herència múltiple:** al formulari s'utilitza `class IncidentDialog(QDialog, Ui_IncidentDialog)`.

Els fitxers `ui_*.py` són generats automàticament, per això els canvis de disseny s'han de fer als fitxers `.ui` i no directament als Python generats.

### 7.3 Senyals i slots

Per connectar els botons i les accions de la interfície hem utilitzat el sistema de senyals i slots de PySide6.

Alguns exemples són:

- `clicked.connect(...)` per connectar els botons de crear, editar i eliminar.
- `QAction.triggered` per a les opcions del menú.
- `accepted` i `rejected` per controlar els botons del formulari.
- `Signal(str)` per als senyals propis del component `BadgeEstatIncidencia`.

A la primera finestra d'Incidències també s'utilitzaven senyals com `textChanged`, `currentIndexChanged`, `selectionChanged` i `doubleClicked` per mantenir actualitzats els filtres i les dades seleccionades.

### 7.4 Model i vista

Per mostrar les incidències hem utilitzat `QTableView` juntament amb `IncidentTableModel`.

Aquest model hereta de `QAbstractTableModel` i implementa els mètodes:

- `rowCount()`: retorna el nombre de files.
- `columnCount()`: retorna el nombre de columnes.
- `data()`: retorna les dades que s'han de mostrar.
- `headerData()`: defineix els títols de les columnes.

Quan les dades canvien, s'utilitza `update_incidents()`, que actualitza el model amb `beginResetModel()` i `endResetModel()`.

També tenim `incident_at(row)`, que permet obtenir la incidència corresponent a la fila seleccionada.

### 7.5 Estils amb QSS

Per modificar l'aspecte de la finestra hem utilitzat un fitxer `.qss`, que funciona de manera semblant als estils CSS.

El fitxer `prova.qss` es carrega des de `main_window.py` i s'aplica amb `setStyleSheet()`.

També hem utilitzat els `objectName` dels controls per poder aplicar estils diferents a cada botó. Per exemple, `QPushButton#btnNueva` permet seleccionar el botó de nova incidència.

### 7.6 Missatges i diàlegs

Per mostrar avisos i demanar confirmacions hem utilitzat `QMessageBox`.

Al projecte s'utilitzen diferents tipus de missatges:

- `warning`: per mostrar errors o avisos.
- `information`: per informar que s'ha realitzat una acció.
- `question`: per demanar confirmació abans d'eliminar una incidència.

El formulari es mostra amb `dialog.exec()` i després es comprova si l'usuari ha acceptat l'operació amb `Accepted`.

### 7.7 Dependències

Les dependències del projecte estan separades en dos fitxers:

- `requirements.txt`: conté les dependències necessàries per executar l'aplicació, principalment `PySide6>=6.7,<7`.
- `requirements-dev.txt`: també inclou les eines per desenvolupar i provar el projecte, com `pytest>=8,<9` i `pytest-qt>=4,<5`.

---

## 8. Estructura de carpetes

L'estructura final del projecte ha quedat organitzada de la manera següent:

```text
Gestor_de_Incidencias/
├── .venv/
├── .vscode/settings.json
├── docs/INTERFICES/
├── gestor_incidencies/
│   ├── __init__.py
│   ├── __main__.py
│   ├── main.py
│   ├── app.py
│   ├── models.py
│   ├── repository.py
│   ├── services.py
│   ├── qt_models.py
│   ├── data/
│   │   └── incidents.json
│   ├── resources/
│   │   └── incidents_seed.json
│   ├── tests/
│   └── ui/
│       ├── main_window.py
│       ├── prova.ui
│       ├── ui_prova.py
│       ├── prova.qss
│       ├── incident_dialog.ui
│       ├── ui_incident_dialog.py
│       ├── dialogs.py
│       ├── main_window.ui
│       ├── ui_mainwindow.py
│       ├── components/
│       │   └── badge_estat_incidencia.py
│       └── INTEGRACION_PROVA.md
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── .gitignore
└── README.md
```

La carpeta `.venv` correspon a l'entorn virtual del projecte i es crea a cada ordinador. La carpeta `docs/INTERFICES/` conté els documents de disseny, les captures i el projecte base.

Dins de `gestor_incidencies/` hi ha el codi principal, les dades, les proves i els fitxers de la interfície.

---

## 9. Proves realitzades

Per comprovar que les diferents parts funcionen, hem preparat proves amb `pytest`.

Per executar-les, utilitzem:

```powershell
python -m pytest -v
```

Actualment tenim **21 proves** repartides de la manera següent:

| Part | Nombre | Què es comprova |
|---|---:|---|
| Repositori | 1 | Crear, consultar, modificar i eliminar incidències. |
| Servei | 16 | Crear incidències, filtrar i tancar, validar que el títol no estigui buit, comprovar la prioritat en text i l'estat inicial, i tota la cerca avançada (text, categoria, dates, combinació de filtres i ordenació). |
| BadgeEstatIncidencia | 4 | Estat inicial, canvi d'estat i senyal, rebuig d'un estat incorrecte i senyal en fer clic. |

Les proves del repositori i del servei es poden executar sense obrir la interfície gràfica.

Les proves del component `BadgeEstatIncidencia` utilitzen `pytest-qt` i necessiten PySide6 instal·lat.

---

## 10. Millores pendents

Tot i que hem aconseguit unir les dues parts i tenir una aplicació funcional, encara hi ha algunes coses que es podrien millorar:

1. ~~Tornar a incorporar el cercador i els filtres a la finestra final~~ (fet, apartat 11). Encara falta recuperar el component `BadgeEstatIncidencia` a la taula.
2. Adaptar el formulari al disseny de Figma, incorporant desplegables per a la categoria, botons d'opció per a la prioritat i l'estat, selector de data amb `QDateEdit` i selector de responsable.
3. Afegir els camps obligatoris amb asterisc i mostrar els errors al costat de cada camp.
4. Unificar l'idioma de tota la interfície, ja que actualment alguns textos de la finestra final estan en castellà.
5. Revisar els estats i les prioritats perquè coincideixin amb els definits al document de disseny.
6. Afegir icones als estats i a les prioritats, i acabar d'ajustar-ne els colors.
7. Incorporar els missatges del catàleg (el missatge de «sense resultats» ja està fet, apartat 11).
8. Afegir les opcions de Configuració i Actualitzar a la barra superior.
9. Fer la prova d'usabilitat amb les tres tasques que s'havien preparat i anotar-ne els resultats.
10. Revisar els fitxers duplicats, especialment `ui/incident_dialog.py`, que repeteix el contingut de `ui_incident_dialog.py`.

Aquestes millores queden pendents per a futures versions del projecte.

---

## 11. Cerca avançada d'incidències

Hem afegit un apartat de **«Búsqueda avanzada»** just a sobre de la taula principal. Permet localitzar incidències combinant diversos criteris i el resultat s'actualitza mentre l'usuari escriu.

### 11.1 Què permet fer

| Control | Funcionament |
|---|---|
| **Cercador de text** | Busca per **ID**, **títol**, **descripció**, categoria, responsable i etiquetes. |
| **Categoria** | Desplegable amb les categories que **existeixen de debò** a les dades (la categoria és text lliure, per tant la llista es genera sola i s'actualitza quan es crea una categoria nova). |
| **Prioritat** | Totes + les 4 prioritats reals de l'enum `Priority` (baixa, mitjana, alta, crítica). |
| **Estat** | Tots + els 4 estats reals de l'enum `Status` (oberta, en procés, bloquejada, tancada). |
| **Data de creació** | Dates ràpides (*Hoy*, *Últimos 7 días*, *Últimos 30 días*, *Este mes*) o **Personalizada…**, que mostra un selector «Desde / Hasta» amb calendari. |
| **Ordenar per** | Per ID (ordre original), Més recents, Més antigues i Major prioritat. |
| **Buscar** | Aplica la cerca a l'instant (també amb la tecla Intro). |
| **Limpiar filtros** | Restableix tots els criteris alhora. |

Tots els filtres es **poden combinar** entre ells (per exemple: text «equip-ui» + prioritat alta + estat oberta + últims 30 dies).

### 11.2 Detalls pensats perquè no sigui «un filtre cutre»

- **Cerca dinàmica amb *debounce*:** en escriure, la taula s'actualitza sola 250 ms després de l'última tecla. Així no es recalcula a cada lletra i la interfície va fluida. Els desplegables actuen a l'instant.
- **Ignora majúscules i accents:** cercar `sessio` troba «sessió», i `confirmacio` troba «confirmació». Molt útil en català.
- **Multiparaula:** `equip ui falta` només mostra les incidències que contenen **totes** les paraules, en qualsevol ordre i en qualsevol camp.
- **Comptador de resultats:** a dalt a la dreta es veu «3 de 8 incidencias». A la barra d'estat també.
- **«Xips» de filtres actius:** sota els controls apareix una etiqueta per cada filtre aplicat (`Prioridad: Alta ✕`). Es pot **clicar per treure només aquell filtre**, sense haver de netejar-ho tot.
- **Missatge de «sense resultats»:** si cap incidència coincideix, apareix centrat sobre la taula «No se han encontrado incidencias» amb un botó per netejar els filtres.
- **Drecera `Ctrl+F`:** porta el cursor directament al cercador.
- **Els filtres es mantenen** en crear, editar o eliminar una incidència (`refresh()` els torna a aplicar).

### 11.3 Com ho hem implementat

Hem **reutilitzat l'arquitectura existent** i no hem creat cap sistema de dades paral·lel: el panell només recull els criteris, el servei filtra les dades reals, i el model de taula mostra el resultat.

```text
AdvancedSearchPanel  --(IncidentFilters)-->  MainWindow.apply_filters()
   (només UI)                                        |
                                                     v
                                  IncidentService.list_incidents(filters)
                                                     |
                                                     v
                              JsonIncidentRepository.list_all()  (incidents.json)
                                                     |
                                                     v
                                  IncidentTableModel.update_incidents()
```

| Fitxer | Canvi |
|---|---|
| `models.py` | `IncidentFilters` ja existia (text, estat, prioritat). Hi hem afegit `category`, `created_from`, `created_to` i `sort`, tots amb valor per defecte (així el codi antic segueix funcionant), el mètode `is_active()` i l'enum nou `SortOrder`. |
| `services.py` | `list_incidents()` ampliat per aplicar tots els filtres combinats i l'ordenació. Afegit `list_categories()` i diverses funcions auxiliars (normalització d'accents, data de creació, ordenació). El filtre de text anterior continua funcionant i ara també cerca per ID i responsable. |
| `ui/components/search_panel.py` | **Fitxer nou.** Component reutilitzable `AdvancedSearchPanel` (un `QFrame`). Emet el senyal `filtersChanged(IncidentFilters)`. No coneix ni el servei ni el repositori. |
| `ui/components/__init__.py`, `ui/__init__.py` | Exporten el nou component. |
| `ui/main_window.py` | Afegeix el panell entre els botons i la taula, el missatge de «sense resultats», la drecera `Ctrl+F` i el mètode `apply_filters()`. `refresh()` ara conserva els filtres. |
| `ui/prova.qss` | Estils nous (a la part final del fitxer) amb els mateixos colors de l'aplicació: `#1A73E8`, `#263B50`, `#DADCE0`, etc. |
| `tests/test_services.py` | 13 proves noves de la cerca avançada. |

**Detalls tècnics:**

- Es treballa amb **senyals i slots**: `textChanged` (amb `QTimer` de *debounce*), `returnPressed`, `clicked` i `currentIndexChanged` envien tots a `filtersChanged`.
- Les opcions de prioritat i estat es generen **recorrent els enums** `Priority` i `Status`, així si s'afegeix un valor nou apareix sol al filtre.
- La data de creació es compara amb la data **local** de l'usuari (`created_at` es guarda en UTC).
- Si l'usuari posa l'interval de dates al revés (Desde > Hasta), es giren automàticament.
- Al «Limpiar filtros» es bloquegen els senyals mentre es restableixen els controls i després s'emet **una sola actualització** (evita parpelleigs).
- **El format de `incidents.json` no ha canviat**, així que les dades existents són totalment compatibles.

### 11.4 Com provar-ho

```powershell
python -m pytest -v
python -m gestor_incidencies
```

A l'aplicació: escriu al cercador, tria una prioritat i una data, i comprova que el comptador i la taula canvien. Prem una etiqueta de filtre per treure'l, o «Limpiar filtros» per veure-ho tot altre cop.
