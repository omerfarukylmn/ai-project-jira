# NotePilot — AI Destekli Not/Doküman Özetleme ve Arama Sistemi

NotePilot, kullanıcıların notlarını ve doküman içeriklerini düzenli şekilde saklamasını, arama/filtreleme yapmasını ve uzun metinleri yapay zeka desteğiyle özetleyebilmesini sağlayan Django tabanlı bir web uygulamasıdır.

Bu proje; **Django**, **Django REST Framework**, **Django ORM**, **Repository Pattern**, **Ollama**, **PDF/TXT dosya işleme**, **Jira Kanban** ve **GitHub Flow** süreçleri kullanılarak geliştirilmiştir.

---

## Projenin Amacı

Ders notları, teknik dokümanlar, araştırma metinleri ve uzun içerikler zamanla dağınık hale gelebilir. Bu proje ile kullanıcıların bu içerikleri tek bir sistemde saklaması, gerektiğinde araması, özetlemesi ve ilişkili notlar arasında bağlantı kurması hedeflenmiştir.

NotePilot klasik bir not uygulamasından farklı olarak:

* PDF/TXT dosyalarından içerik çıkarabilir.
* Ollama ile yapay zeka destekli özet ve etiket üretebilir.
* Kullanıcıya özel not yönetimi sağlar.
* Notlar arasında bağlantı kurarak küçük bir bilgi ağı oluşturabilir.
* REST API üzerinden temel işlemleri destekler.
* Modern ve kullanıcı dostu bir arayüz sunar.

---

## Temel Özellikler

* Kullanıcı kayıt, giriş ve çıkış sistemi
* Kullanıcıya özel not oluşturma ve listeleme
* PDF/TXT dosyasından not içeriği oluşturma
* Ollama ile AI destekli özet oluşturma
* Ollama ile AI destekli etiket üretme
* Başlık, içerik, özet ve etiket alanlarında gelişmiş arama
* Etikete göre filtreleme
* En yeni, en eski, son güncellenen ve başlığa göre sıralama
* Notlar arasında bağlantı kurma
* Bir nota bağlanan diğer notları görüntüleme
* Django REST Framework ile API endpointleri
* Repository Pattern ile veri erişim katmanı
* Premium arayüz tasarımı
* Unit test desteği

---

## Kullanılan Teknolojiler

| Kategori         | Teknoloji / Araç            | Kullanım Amacı                    |
| ---------------- | --------------------------- | --------------------------------- |
| Programlama Dili | Python                      | Backend geliştirme                |
| Web Framework    | Django                      | Ana web uygulaması                |
| REST API         | Django REST Framework       | API endpointleri                  |
| ORM              | Django ORM                  | Veritabanı işlemleri              |
| Veritabanı       | SQLite                      | Geliştirme ortamında veri saklama |
| AI Servisi       | Ollama                      | Özetleme ve etiket üretme         |
| PDF İşleme       | pypdf                       | PDF dosyalarından metin çıkarma   |
| Frontend         | Django Templates, HTML, CSS | Kullanıcı arayüzü                 |
| Proje Yönetimi   | Jira Kanban                 | Epic, Story ve Task takibi        |
| Sürüm Kontrolü   | Git / GitHub                | Branch, commit, PR ve code review |
| Test             | Django Test Framework       | Unit test çalışmaları             |

---

## Proje Klasör Yapısı

```text
notepilot/
├── accounts/
│   ├── templates/accounts/
│   │   ├── login.html
│   │   └── register.html
│   ├── forms.py
│   ├── urls.py
│   └── views.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── notes/
│   ├── templates/notes/
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── note_detail.html
│   │   └── note_form.html
│   ├── ai_service.py
│   ├── document_service.py
│   ├── forms.py
│   ├── models.py
│   ├── repositories.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Kurulum

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları takip edebilirsiniz.

### 1. Repoyu klonlayın

```bash
git clone https://github.com/omerfarukylmn/ai-project-jira.git
cd ai-project-jira
```

Proje klasörünüz farklı isimdeyse ilgili klasöre geçiş yapmanız yeterlidir.

### 2. Sanal ortam oluşturun

```bash
python3 -m venv venv
```

### 3. Sanal ortamı aktif edin

macOS / Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

### 4. Bağımlılıkları yükleyin

```bash
pip install -r requirements.txt
```

### 5. Migration işlemlerini çalıştırın

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Geliştirme sunucusunu başlatın

```bash
python manage.py runserver
```

Uygulama varsayılan olarak şu adreste çalışır:

```text
http://127.0.0.1:8000/
```

---

## Ollama Kurulumu ve AI Özellikleri

Projede yapay zeka destekli özetleme ve etiketleme için **Ollama** kullanılmıştır.

Ollama servisinin çalışması için ayrı bir terminalde şu komut kullanılabilir:

```bash
ollama serve
```

Kullanılan model sistemde yoksa örnek olarak şu komutla indirilebilir:

```bash
ollama pull gemma3
```

Proje varsayılan olarak aşağıdaki ortam değişkenlerini kullanacak şekilde hazırlanmıştır:

```env
OLLAMA_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=gemma3
OLLAMA_TIMEOUT=120
```

Bu değerler `.env` dosyası üzerinden değiştirilebilir.

> Not: Ollama çalışmıyorsa uygulamanın temel not özellikleri çalışmaya devam eder. Sadece AI özetleme ve etiketleme işlemlerinde hata mesajı alınabilir.

---

## Kullanım Akışı

1. Kullanıcı sisteme kayıt olur.
2. Giriş yaptıktan sonra kendi notlarını görüntüler.
3. Yeni not oluşturabilir.
4. İsterse PDF/TXT dosyası yükleyerek dosya içeriğinden not oluşturabilir.
5. Not detay sayfasında AI ile özet oluşturabilir.
6. AI ile etiket üretebilir.
7. Notları başlık, içerik, özet veya etiket üzerinden arayabilir.
8. İlgili notları birbirine bağlayarak bilgi ağı oluşturabilir.

---

## API Endpointleri

| Method | Endpoint                           | Yetki         | Açıklama                              |
| ------ | ---------------------------------- | ------------- | ------------------------------------- |
| GET    | `/api/notes/`                      | Giriş gerekli | Kullanıcının kendi notlarını listeler |
| POST   | `/api/notes/`                      | Giriş gerekli | Yeni not oluşturur                    |
| GET    | `/api/notes/<note_id>/`            | Giriş gerekli | Seçilen notun detayını döner          |
| POST   | `/api/notes/upload-document/`      | Giriş gerekli | PDF/TXT dosyasından not oluşturur     |
| POST   | `/api/notes/<note_id>/ai-summary/` | Giriş gerekli | Not için AI özeti oluşturur           |
| POST   | `/api/notes/<note_id>/ai-tags/`    | Giriş gerekli | Not için AI etiketleri oluşturur      |
| GET    | `/api/notes/<note_id>/links/`      | Giriş gerekli | Notun bağlantılı notlarını listeler   |
| POST   | `/api/notes/<note_id>/links/`      | Giriş gerekli | Nota bağlantı ekler                   |
| DELETE | `/api/notes/<note_id>/links/`      | Giriş gerekli | Not bağlantısını kaldırır             |

---

## Arama ve Filtreleme

Ana sayfada kullanıcı kendi notları arasında arama yapabilir.

Desteklenen alanlar:

* Başlık
* İçerik
* Özet
* Etiket

API üzerinden örnek kullanım:

```text
/api/notes/?q=django
/api/notes/?tag=yapay zeka
/api/notes/?sort=oldest
/api/notes/?q=django&tag=proje&sort=updated
```

Desteklenen sıralama seçenekleri:

* `newest`
* `oldest`
* `updated`
* `title_az`
* `title_za`

---

## Veritabanı ve ORM

Projede veritabanı işlemleri Django ORM üzerinden yürütülmüştür. Ham SQL kullanılmamıştır.

Temel modeller:

* User
* Note
* Note linked_notes ilişkisi

Notlar kullanıcıya `owner` alanı ile bağlanır. Böylece her kullanıcı sadece kendi notlarına erişebilir.

Notlar arası bağlantı için `ManyToManyField` kullanılmıştır. Bu yapı sayesinde bir not başka notlarla ilişkilendirilebilir.

---

## Repository Pattern

Veri erişim işlemleri doğrudan view katmanında dağınık şekilde tutulmamış, `NoteRepository` sınıfı üzerinden yönetilmiştir.

Repository katmanında yer alan bazı işlemler:

* Not listeleme
* Kullanıcıya göre not getirme
* Not oluşturma
* Not arama ve filtreleme
* Not sıralama
* Bağlantılı notları getirme
* Notlar arasında bağlantı ekleme ve kaldırma

Bu yapı, kodun daha okunabilir ve sürdürülebilir olmasını sağlamıştır.

---

## Testler

Projede Django test altyapısı kullanılmıştır.

Testleri çalıştırmak için:

```bash
python manage.py test
```

Sistem kontrolü için:

```bash
python manage.py check
```

---

## Git ve GitHub Workflow

Projede geliştirmeler doğrudan `main` branch üzerinde yapılmamıştır. Her özellik için ayrı feature branch açılmıştır.

Örnek branch isimleri:

```text
feature/ADNOVAS-9-auth-user-notes
feature/ADNOVAS-10-note-document-upload
feature/ADNOVAS-11-ollama-ai-service
feature/ADNOVAS-12-advanced-note-search
feature/ADNOVAS-13-note-linking
feature/ADNOVAS-14-premium-ui-design
```

Genel geliştirme akışı:

1. Jira kartı oluşturulur.
2. Kart `In Progress` durumuna alınır.
3. Main branch’ten feature branch açılır.
4. Geliştirme yapılır.
5. Commit atılır.
6. GitHub’a push edilir.
7. Pull Request açılır.
8. Takım üyesi code review yapar.
9. Onay sonrası PR merge edilir.
10. Jira kartı `Done` durumuna alınır.

---

## Jira Kanban Süreci

Proje Jira Kanban panosu üzerinden takip edilmiştir.

Kullanılan temel sütunlar:

* To Do
* In Progress
* Code Review
* Done

Projede Epic, Story ve Task ayrımına dikkat edilmiştir. Geliştirmeler Jira kartlarıyla ilişkilendirilmiş, GitHub branch ve Pull Request bilgileri Jira Development panelinde takip edilmiştir.

---

## Takım Üyeleri

| Ad Soyad          | Rol                                                   |
| ----------------- | ----------------------------------------------------- |
| Ömer Faruk Yelman | Backend geliştirme, UI/UX tasarım, Jira-GitHub süreci |
| Emirhan           | API geliştirme, arama/filtreleme, test desteği        |
| Emirhan Erdem     | AI servisleri, code review, not bağlantıları desteği  |

---

## Projenin Mevcut Durumu

Proje geliştirme ortamında çalışır durumdadır. Kullanıcılar kayıt olup giriş yapabilir, not oluşturabilir, PDF/TXT dosyalarından içerik aktarabilir, AI destekli özet ve etiket üretebilir, notlar arasında bağlantı kurabilir ve gelişmiş arama/filtreleme işlemleri yapabilir.

---

## Gelecek Geliştirmeler

Projede ilerleyen aşamalarda şu geliştirmeler yapılabilir:

* PostgreSQL veritabanına geçiş
* Render veya Railway üzerinde canlı deployment
* GitHub Actions ile CI/CD pipeline
* Semantik arama için embedding tabanlı yapı
* Daha fazla dosya formatı desteği
* Mobil uygulama desteği
* Kullanıcılar arası ortak not paylaşımı
* Daha gelişmiş AI soru-cevap sistemi

---

## Lisans

Bu proje BMÜ326 Yazılım Mühendisliği dersi dönem projesi kapsamında geliştirilmişt

CI/CD automatic deployment verified on Render.