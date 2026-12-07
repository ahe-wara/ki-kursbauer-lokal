// Starter des lokalen KI-Kursbauers: startet Datenbank und Webserver unsichtbar, richtet beim ersten Start alles ein
// und öffnet Moodle angemeldet im Browser. Kompiliert mit dem csc.exe aus .NET Framework 4 (C# 5, keine neueren Sprachmittel).
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;

static class Programm
{
    public const int PORT = 8642;
    public const int DBPORT = 3342;

    [STAThread]
    static void Main(string[] args)
    {
        bool hintergrund = Array.IndexOf(args, "/hintergrund") >= 0;
        bool erstes;
        using (Mutex mutex = new Mutex(true, "Local\\KI-Kursbauer-Starter", out erstes))
        {
            if (!erstes)
            {
                // Läuft schon: nur den Browser öffnen (sobald Moodle bereit ist).
                if (!hintergrund && Dienste.WartePort(PORT, 180)) Dienste.MoodleOeffnen();
                return;
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new Fenster(hintergrund));
        }
    }
}

static class Dienste
{
    public static readonly string App = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
    // KB_TEST_DATEN / KB_TEST_DOKUMENTE nur für Tests auf dem Bau-Rechner (sonst die echten Ordner des Benutzers).
    public static readonly string Daten = Umgebungswert("KB_TEST_DATEN", Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "KI-Kursbauer", "daten"));
    public static readonly string Dokumente = Umgebungswert("KB_TEST_DOKUMENTE",
        Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments));
    public static readonly string Arbeitsordner = Path.Combine(Dokumente, "KI-Kursbauer");

    static string Umgebungswert(string name, string standard)
    {
        string wert = Environment.GetEnvironmentVariable(name);
        return string.IsNullOrEmpty(wert) ? standard : wert;
    }

    static Process datenbank, webserver, cron;
    static IntPtr job = IntPtr.Zero;

    public static string Vorwaerts(string pfad) { return pfad.Replace('\\', '/'); }

    public static void Umgebung()
    {
        Environment.SetEnvironmentVariable("KB_APP", Vorwaerts(App));
        Environment.SetEnvironmentVariable("KB_DATA", Vorwaerts(Daten));
        Environment.SetEnvironmentVariable("KB_PORT", Programm.PORT.ToString());
        Environment.SetEnvironmentVariable("KB_DBPORT", Programm.DBPORT.ToString());
        // PHP-Erweiterungen (curl, intl, sodium …) brauchen DLLs aus dem PHP-Ordner – auch im Apache-Prozess.
        Environment.SetEnvironmentVariable("PATH", Path.Combine(App, "php") + ";" + Path.Combine(App, "apache", "bin") + ";" +
            Environment.GetEnvironmentVariable("PATH"));
        Directory.CreateDirectory(Path.Combine(Daten, "logs"));
        // Alle gestarteten Programme hängen an diesem Job: endet der Starter, enden sie mit.
        job = CreateJobObject(IntPtr.Zero, null);
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION info = new JOBOBJECT_EXTENDED_LIMIT_INFORMATION();
        info.BasicLimitInformation.LimitFlags = 0x2000; // JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        int laenge = Marshal.SizeOf(typeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION));
        IntPtr p = Marshal.AllocHGlobal(laenge);
        Marshal.StructureToPtr(info, p, false);
        SetInformationJobObject(job, 9, p, (uint)laenge);
        Marshal.FreeHGlobal(p);
    }

    public static void Log(string text)
    {
        try
        {
            File.AppendAllText(Path.Combine(Daten, "logs", "starter.log"),
                DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + "  " + text + Environment.NewLine, Encoding.UTF8);
        }
        catch (Exception) { }
    }

    public static bool PortFrei(int port)
    {
        try
        {
            using (TcpClient c = new TcpClient()) { c.Connect("127.0.0.1", port); }
            return false;
        }
        catch (SocketException) { return true; }
    }

    public static bool WartePort(int port, int sekunden)
    {
        DateTime ende = DateTime.Now.AddSeconds(sekunden);
        while (DateTime.Now < ende)
        {
            if (!PortFrei(port)) return true;
            Thread.Sleep(500);
        }
        return false;
    }

    static string Q(string s) { return "\"" + s + "\""; }

    static Process Starte(string exe, string argumente, string ordner)
    {
        ProcessStartInfo si = new ProcessStartInfo(exe, argumente);
        si.UseShellExecute = false;
        si.CreateNoWindow = true;
        si.WorkingDirectory = ordner;
        Process p = Process.Start(si);
        if (job != IntPtr.Zero) AssignProcessToJobObject(job, p.Handle);
        return p;
    }

    /// <summary>Führt ein Programm aus, schreibt die Ausgabe ins Log und gibt den Exit-Code zurück.</summary>
    static int Ausfuehren(string exe, string argumente, string ordner, string logname)
    {
        ProcessStartInfo si = new ProcessStartInfo(exe, argumente);
        si.UseShellExecute = false;
        si.CreateNoWindow = true;
        si.WorkingDirectory = ordner;
        si.RedirectStandardOutput = true;
        si.RedirectStandardError = true;
        si.StandardOutputEncoding = Encoding.UTF8;
        si.StandardErrorEncoding = Encoding.UTF8;
        using (Process p = Process.Start(si))
        {
            if (job != IntPtr.Zero) AssignProcessToJobObject(job, p.Handle);
            string fehler = "";
            Thread t = new Thread(delegate() { fehler = p.StandardError.ReadToEnd(); });
            t.Start();
            string aus = p.StandardOutput.ReadToEnd();
            p.WaitForExit();
            t.Join();
            File.AppendAllText(Path.Combine(Daten, "logs", logname),
                DateTime.Now + Environment.NewLine + aus + fehler + Environment.NewLine, Encoding.UTF8);
            return p.ExitCode;
        }
    }

    static void KopiereOrdner(string quelle, string ziel)
    {
        Directory.CreateDirectory(ziel);
        foreach (string d in Directory.GetDirectories(quelle, "*", SearchOption.AllDirectories))
            Directory.CreateDirectory(ziel + d.Substring(quelle.Length));
        foreach (string f in Directory.GetFiles(quelle, "*", SearchOption.AllDirectories))
            File.Copy(f, ziel + f.Substring(quelle.Length), true);
    }

    /// <summary>Kopiert vor einem Update den Datenbankordner nach Datenordner\sicherung_vor_update (die Datenbank läuft da noch
    /// nicht). Es gibt immer nur eine Sicherung. Gibt es schon eine für genau diesen neuen Stand – etwa weil die Aktualisierung
    /// abgebrochen ist –, bleibt sie stehen und wird nicht mit der halb aktualisierten Datenbank überschrieben.</summary>
    static void SichernVorUpdate(string stand, string alterStand, Action<string> status)
    {
        string ziel = Path.Combine(Daten, "sicherung_vor_update");
        string kennung = Path.Combine(ziel, "fuer_stand.txt");
        if (File.Exists(kennung) && File.ReadAllText(kennung).Trim() == stand)
        {
            Log("Sicherung vor dem Update auf " + stand + " liegt schon vor");
            return;
        }
        status("Update: Sicherung der Datenbank …");
        try
        {
            if (Directory.Exists(ziel)) Directory.Delete(ziel, true);
            KopiereOrdner(Path.Combine(Daten, "db"), Path.Combine(ziel, "db"));
            File.WriteAllText(Path.Combine(ziel, "LIESMICH.txt"),
                "Sicherung der Datenbank vom " + DateTime.Now + ", angelegt vor dem Update von Bau-Stand " + alterStand +
                " auf " + stand + "." + Environment.NewLine + Environment.NewLine +
                "Zurückholen, falls die Aktualisierung fehlgeschlagen ist:" + Environment.NewLine +
                "1. KI-Kursbauer Lokal beenden." + Environment.NewLine +
                "2. Die vorherige Version von KI-Kursbauer Lokal wieder installieren (die Sicherung passt nur zu ihr)." +
                Environment.NewLine +
                "3. Den Ordner „db“ im Datenordner löschen und den Ordner „db“ von hier an seine Stelle kopieren." +
                Environment.NewLine + "4. Die Datei claude_eingetragen.txt im Datenordner löschen, dann starten." + Environment.NewLine +
                Environment.NewLine + "Hochgeladene Dateien (moodledata) werden nicht mitgesichert; Moodle legt sie beim Update " +
                "nicht neu an, sie passen weiter zur gesicherten Datenbank." + Environment.NewLine, Encoding.UTF8);
            File.WriteAllText(kennung, stand);   // zuletzt: erst damit gilt die Sicherung als vollständig
            Log("Datenbank gesichert vor dem Update auf " + stand);
        }
        catch (Exception e)
        {
            throw new Exception("Vor dem Update konnte die Datenbank nicht gesichert werden (" + e.Message + "). " +
                "Ist genug Platz auf dem Laufwerk? Ohne Sicherung wird Moodle nicht aktualisiert.");
        }
    }

    /// <summary>Startet alles. Meldet den Fortschritt über status(); wirft eine Ausnahme mit lesbarem Text bei Fehlern.</summary>
    public static void Starten(Action<string> status)
    {
        if (!PortFrei(Programm.PORT) || !PortFrei(Programm.DBPORT))
            throw new Exception("Port " + Programm.PORT + " oder " + Programm.DBPORT +
                " ist belegt. Läuft KI-Kursbauer Lokal schon unter einem anderen Benutzer, oder ein anderes Programm?");

        bool ersterStart = !Directory.Exists(Path.Combine(Daten, "db"));
        if (ersterStart)
        {
            status("Erster Start: Moodle wird eingerichtet (ca. 1–2 Minuten) …");
            Log("Erster Start, kopiere Vorlage");
            KopiereOrdner(Path.Combine(App, "vorlage"), Daten);
        }

        // Bau-Stand (version.txt): ändert er sich, war das ein Update – dann vor allem anderen die Datenbank sichern.
        string marke = Path.Combine(Daten, "claude_eingetragen.txt");
        string stand = File.Exists(Path.Combine(App, "version.txt")) ? File.ReadAllText(Path.Combine(App, "version.txt")).Trim() : "";
        bool neuerStand = !File.Exists(marke) || File.ReadAllText(marke).Trim() != stand;
        if (neuerStand && !ersterStart)
            SichernVorUpdate(stand, File.Exists(marke) ? File.ReadAllText(marke).Trim() : "unbekannt", status);

        status("Datenbank startet …");
        string db = Vorwaerts(App) + "/mariadb";
        string d = Vorwaerts(Daten);
        datenbank = Starte(Path.Combine(App, "mariadb", "bin", "mariadbd.exe"),
            "--no-defaults " + Q("--basedir=" + db) + " " + Q("--datadir=" + d + "/db") + " --port=" + Programm.DBPORT +
            " --bind-address=127.0.0.1 --skip-name-resolve --character-set-server=utf8mb4" +
            " --collation-server=utf8mb4_unicode_ci --innodb-buffer-pool-size=256M --innodb-log-file-size=48M --max-allowed-packet=64M --skip-log-bin " +
            Q("--log-error=" + d + "/logs/mariadb.err"), App);
        if (!WartePort(Programm.DBPORT, 90))
            throw new Exception("Die Datenbank startet nicht. Details: " + Path.Combine(Daten, "logs", "mariadb.err"));

        string php = Path.Combine(App, "php", "php.exe");
        string moodle = Path.Combine(App, "moodle");
        if (!File.Exists(Path.Combine(Daten, "token.txt")))
        {
            status("Erster Start: Zugang für Claude wird eingerichtet …");
            if (Ausfuehren(php, Q(Path.Combine(App, "setup", "ersteinrichtung.php")), moodle, "ersteinrichtung.log") != 0)
                throw new Exception("Die Ersteinrichtung ist fehlgeschlagen. Details: " +
                    Path.Combine(Daten, "logs", "ersteinrichtung.log"));
        }
        // Beim ersten Start und nach jedem Update (anderer Bau-Stand in version.txt): Claude-Eintrag und Arbeitsordner auffrischen
        if (neuerStand)
        {
            // Nach einem Update: Die Datenbank im Datenordner stammt von der alten Version – Moodle und Plugins aktualisieren.
            // Beim allerersten Start passt die Vorlage zum Programm, dann ist nichts zu tun.
            if (!ersterStart)
            {
                status("Update: Moodle wird aktualisiert (kann einige Minuten dauern) …");
                if (Ausfuehren(php, Q(Path.Combine(moodle, "admin", "cli", "upgrade.php")) + " --non-interactive", moodle,
                        "aktualisierung.log") != 0)
                    throw new Exception("Die Aktualisierung von Moodle ist fehlgeschlagen. Details: " +
                        Path.Combine(Daten, "logs", "aktualisierung.log"));
            }
            status("Claude wird mit Moodle verbunden …");
            int rc = Ausfuehren(Path.Combine(App, "python", "python.exe"),
                Q(Path.Combine(App, "setup", "claude_eintragen.py")) + " " + Q(App) + " " + Q(Daten) + " " +
                Q(Dokumente), App, "claude_eintragen.log");
            if (rc != 0)
                throw new Exception("Claude konnte nicht verbunden werden. Details: " +
                    Path.Combine(Daten, "logs", "claude_eintragen.log"));
            File.WriteAllText(marke, stand);
        }

        // Schlüssel für Koreki (Dienst „Koreki“): eigener je Installation, auch für Installationen aus der Zeit vor dem Koreki-Plugin
        if (!File.Exists(Path.Combine(Daten, "koreki_token.txt")))
        {
            status("Zugang für Koreki wird eingerichtet …");
            if (Ausfuehren(php, Q(Path.Combine(App, "setup", "koreki_zugang.php")), moodle, "koreki_zugang.log") != 0)
                Log("Koreki-Schlüssel konnte nicht erzeugt werden, siehe logs/koreki_zugang.log");
        }

        // Einmalig: den Admin in allen vorhandenen Kursen als Lehrkraft einschreiben. Neue Kurse schreibt der Kursbauer
        // selbst ein (ab 1.2.0+ahe.2); ältere Kurse wären sonst für Koreki („Aus Moodle holen“) unsichtbar.
        if (!File.Exists(Path.Combine(Daten, "admin_eingeschrieben.txt")))
        {
            status("Kurse werden für Koreki vorbereitet …");
            if (Ausfuehren(php, Q(Path.Combine(App, "setup", "admin_einschreiben.php")), moodle, "admin_einschreiben.log") != 0)
                Log("Einschreiben in die vorhandenen Kurse fehlgeschlagen, siehe logs/admin_einschreiben.log");
        }

        status("Webserver startet …");
        string apache = Path.Combine(App, "apache");
        webserver = Starte(Path.Combine(apache, "bin", "httpd.exe"),
            "-d " + Q(Vorwaerts(apache)) + " -f " + Q(Vorwaerts(apache) + "/conf/httpd.conf"), apache);
        if (!WartePort(Programm.PORT, 60))
            throw new Exception("Der Webserver startet nicht. Details: " + Path.Combine(Daten, "logs", "apache_fehler.log"));
        Log("Moodle läuft");
    }

    /// <summary>Moodle-Cron einmal anstoßen, wenn der letzte Lauf fertig ist.</summary>
    public static void Cron()
    {
        if (cron != null && !cron.HasExited) return;
        try
        {
            cron = Starte(Path.Combine(App, "php", "php.exe"), Q(Path.Combine(App, "moodle", "admin", "cli", "cron.php")),
                Path.Combine(App, "moodle"));
        }
        catch (Exception e) { Log("Cron: " + e.Message); }
    }

    public static void MoodleOeffnen()
    {
        const string zeichen = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789";
        byte[] zufall = new byte[32];
        using (RNGCryptoServiceProvider r = new RNGCryptoServiceProvider()) { r.GetBytes(zufall); }
        StringBuilder sb = new StringBuilder();
        foreach (byte b in zufall) sb.Append(zeichen[b % zeichen.Length]);
        File.WriteAllText(Path.Combine(Daten, "start.key"), sb.ToString());
        Process.Start("http://127.0.0.1:" + Programm.PORT + "/kursbauer_start.php?k=" + sb);
    }

    public static string Zugang(string schluessel)
    {
        try
        {
            string text = File.ReadAllText(Path.Combine(Daten, "zugang.php"));
            Match m = Regex.Match(text, "'" + schluessel + "' => '([^']*)'");
            return m.Success ? m.Groups[1].Value : "";
        }
        catch (Exception) { return ""; }
    }

    /// <summary>Schlüssel für den Dienst „Koreki“ (leer, wenn noch keiner angelegt ist).</summary>
    public static string KorekiSchluessel()
    {
        try { return File.ReadAllText(Path.Combine(Daten, "koreki_token.txt")).Trim(); }
        catch (Exception) { return ""; }
    }

    public static void Beenden()
    {
        try { if (cron != null && !cron.HasExited) cron.Kill(); } catch (Exception) { }
        try { if (webserver != null && !webserver.HasExited) webserver.Kill(); } catch (Exception) { }
        if (datenbank != null && !datenbank.HasExited)
        {
            // Datenbank sauber herunterfahren, damit nichts beschädigt wird.
            try
            {
                string pw = Zugang("dbpass");
                if (pw == "") pw = "kursbauer-bau";
                Ausfuehren(Path.Combine(App, "mariadb", "bin", "mariadb-admin.exe"),
                    "-ukursbauer -p" + pw + " -h127.0.0.1 -P" + Programm.DBPORT + " shutdown", App, "beenden.log");
                datenbank.WaitForExit(30000);
            }
            catch (Exception e) { Log("Beenden: " + e.Message); }
            try { if (!datenbank.HasExited) datenbank.Kill(); } catch (Exception) { }
        }
        Log("beendet");
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
    static extern IntPtr CreateJobObject(IntPtr a, string name);
    [DllImport("kernel32.dll")]
    static extern bool SetInformationJobObject(IntPtr job, int infoType, IntPtr info, uint laenge);
    [DllImport("kernel32.dll")]
    static extern bool AssignProcessToJobObject(IntPtr job, IntPtr prozess);

    [StructLayout(LayoutKind.Sequential)]
    struct JOBOBJECT_BASIC_LIMIT_INFORMATION
    {
        public long PerProcessUserTimeLimit, PerJobUserTimeLimit;
        public uint LimitFlags;
        public UIntPtr MinimumWorkingSetSize, MaximumWorkingSetSize;
        public uint ActiveProcessLimit;
        public UIntPtr Affinity;
        public uint PriorityClass, SchedulingClass;
    }
    [StructLayout(LayoutKind.Sequential)]
    struct IO_COUNTERS
    {
        public ulong a, b, c, d, e, f;
    }
    [StructLayout(LayoutKind.Sequential)]
    struct JOBOBJECT_EXTENDED_LIMIT_INFORMATION
    {
        public JOBOBJECT_BASIC_LIMIT_INFORMATION BasicLimitInformation;
        public IO_COUNTERS IoInfo;
        public UIntPtr ProcessMemoryLimit, JobMemoryLimit, PeakProcessMemoryUsed, PeakJobMemoryUsed;
    }
}

class Fenster : Form
{
    readonly bool hintergrund;
    readonly Label status = new Label();
    readonly ProgressBar balken = new ProgressBar();
    readonly Button oeffnen = new Button(), ordner = new Button(), beenden = new Button();
    readonly LinkLabel zugang = new LinkLabel(), koreki = new LinkLabel();
    readonly System.Windows.Forms.Timer cronTakt = new System.Windows.Forms.Timer();
    bool laeuft, beendet;

    public Fenster(bool hintergrund)
    {
        this.hintergrund = hintergrund;
        Text = "KI-Kursbauer Lokal";
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (Exception) { }
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(480, 520);
        Font = new Font("Segoe UI", 10f);
        BackColor = Color.White;

        Label titel = new Label();
        titel.Text = "KI-Kursbauer Lokal";
        titel.Font = new Font("Segoe UI Semibold", 16f);
        titel.ForeColor = Color.FromArgb(0x1f, 0x4e, 0x79);
        titel.SetBounds(20, 14, 440, 34);
        Label unter = new Label();
        unter.Text = "Eigenes Moodle auf Ihrem Rechner – mit direkter Claude-Anbindung.";
        unter.ForeColor = Color.DimGray;
        unter.SetBounds(20, 48, 440, 22);
        status.SetBounds(20, 82, 440, 44);
        status.Text = "Wird gestartet …";
        balken.SetBounds(20, 128, 440, 10);
        balken.Style = ProgressBarStyle.Marquee;

        oeffnen.Text = "Moodle öffnen";
        oeffnen.SetBounds(20, 160, 140, 34);
        oeffnen.Enabled = false;
        oeffnen.Click += delegate { Dienste.MoodleOeffnen(); };
        ordner.Text = "Arbeitsordner";
        ordner.SetBounds(170, 160, 140, 34);
        ordner.Click += delegate
        {
            if (Directory.Exists(Dienste.Arbeitsordner)) Process.Start("explorer.exe", "\"" + Dienste.Arbeitsordner + "\"");
        };
        beenden.Text = "Beenden";
        beenden.SetBounds(320, 160, 140, 34);
        beenden.Click += delegate { Close(); };
        zugang.Text = "Anmeldedaten anzeigen";
        zugang.SetBounds(20, 202, 170, 22);
        zugang.Font = new Font("Segoe UI", 8.5f);
        zugang.LinkClicked += delegate
        {
            MessageBox.Show(this, "Adresse: http://127.0.0.1:" + Programm.PORT + "\nBenutzername: " + Dienste.Zugang("adminuser") +
                "\nPasswort: " + Dienste.Zugang("adminpass") + "\n\nNormalerweise brauchen Sie das nicht: " +
                "„Moodle öffnen“ meldet Sie automatisch an.", "Anmeldedaten", MessageBoxButtons.OK, MessageBoxIcon.Information);
        };
        koreki.Text = "Mit Koreki verbinden";
        koreki.SetBounds(200, 202, 200, 22);
        koreki.Font = new Font("Segoe UI", 8.5f);
        koreki.LinkClicked += delegate
        {
            string schluessel = Dienste.KorekiSchluessel();
            if (schluessel == "")
            {
                MessageBox.Show(this, "Der Schlüssel für Koreki wird beim Start von Moodle angelegt. Bitte warten, bis " +
                    "„Moodle läuft“ erscheint, und es dann noch einmal versuchen.", "Koreki", MessageBoxButtons.OK,
                    MessageBoxIcon.Information);
                return;
            }
            try { Clipboard.SetText(schluessel); } catch (Exception) { }
            MessageBox.Show(this, "Koreki (https://koreki.org) kann Testversuche aus diesem Moodle holen und die bestätigten " +
                "Punkte zurückschreiben.\n\nIn Koreki: Einstellungen › Moodle verbinden\n\nAdresse: http://127.0.0.1:" +
                Programm.PORT + "\nSchlüssel: " + schluessel + "\n\nDer Schlüssel ist schon in der Zwischenablage – in Koreki " +
                "einfügen. Er gilt nur für dieses Moodle; nicht weitergeben. Moodle muss laufen, solange Koreki darauf zugreift.",
                "Mit Koreki verbinden", MessageBoxButtons.OK, MessageBoxIcon.Information);
        };
        Label wieder = new Label();
        wieder.Text = "Später wiederfinden: Symbol „KI-Kursbauer Lokal“ auf dem Desktop oder im Startmenü. " +
            "Moodle läuft, solange dieses Fenster offen ist – minimieren ist in Ordnung.";
        wieder.Font = new Font("Segoe UI", 8.5f);
        wieder.ForeColor = Color.DimGray;
        wieder.SetBounds(20, 452, 440, 36);
        Controls.AddRange(new Control[] { titel, unter, status, balken, oeffnen, ordner, beenden, zugang, koreki, Kurzanleitung(), wieder });

        // Fußzeile: Rechte und Lizenzen
        LinkLabel fuss = new LinkLabel();
        fuss.Text = "© 2026 Andreas Heid · Nutzungsbedingungen · Fremde Software";
        fuss.Font = new Font("Segoe UI", 8f);
        fuss.ForeColor = Color.DimGray;
        fuss.LinkColor = Color.FromArgb(0x1f, 0x4e, 0x79);
        fuss.SetBounds(20, 494, 440, 20);
        fuss.Links.Clear();
        int a = fuss.Text.IndexOf("Nutzungsbedingungen"), b = fuss.Text.IndexOf("Fremde Software");
        fuss.Links.Add(a, "Nutzungsbedingungen".Length, "LIZENZ.txt");
        fuss.Links.Add(b, "Fremde Software".Length, "DRITTANBIETER.txt");
        fuss.LinkClicked += delegate(object s, LinkLabelLinkClickedEventArgs ev)
        {
            string datei = Path.Combine(Dienste.App, (string)ev.Link.LinkData);
            if (File.Exists(datei)) Process.Start("notepad.exe", "\"" + datei + "\"");
        };
        Controls.Add(fuss);

        cronTakt.Interval = 60000;
        cronTakt.Tick += delegate { Dienste.Cron(); };

        if (hintergrund) WindowState = FormWindowState.Minimized;
    }

    const string BEISPIEL = "Baue mir im Kursbereich „Meine Kurse“ einen Kurs für die Einjährige Berufsfachschule " +
        "Elektrotechnik zum Thema „Elektrische Ladung“ mit zwei Lerneinheiten zu je 90 Minuten.";

    // Kasten „So legen Sie mit Claude los“ unter den Knöpfen
    Control Kurzanleitung()
    {
        Panel p = new Panel();
        p.SetBounds(20, 230, 440, 214);
        p.BackColor = Color.FromArgb(0xee, 0xf5, 0xfc);
        p.Paint += delegate(object s, PaintEventArgs ev)
        {
            using (SolidBrush rand = new SolidBrush(Color.FromArgb(0x0f, 0x6c, 0xbf))) ev.Graphics.FillRectangle(rand, 0, 0, 5, p.Height);
        };
        Label kopf = new Label();
        kopf.Text = "So legen Sie mit Claude los";
        kopf.Font = new Font("Segoe UI Semibold", 11f);
        kopf.ForeColor = Color.FromArgb(0x0f, 0x6c, 0xbf);
        kopf.SetBounds(16, 8, 410, 24);
        p.Controls.Add(kopf);
        string[] schritte = {
            "Claude-App öffnen (war sie schon offen: einmal ganz beenden und neu starten).",
            "Links oben „Code“ wählen und als Ordner „Dokumente › KI-Kursbauer“ öffnen.",
            "Wunsch in eigenen Worten schreiben – z. B. das Beispiel unten. Fragt Claude nach einer Erlaubnis: „Erlauben“.",
            "Ergebnis ansehen: „Moodle öffnen“. Neue Kurse sind zuerst verborgen, bis Sie sie prüfen." };
        int y = 36;
        for (int i = 0; i < schritte.Length; i++)
        {
            Label nr = new Label();
            nr.Text = (i + 1).ToString();
            nr.Font = new Font("Segoe UI Semibold", 9f);
            nr.ForeColor = Color.White;
            nr.BackColor = Color.FromArgb(0x0f, 0x6c, 0xbf);
            nr.TextAlign = ContentAlignment.MiddleCenter;
            nr.SetBounds(16, y + 1, 20, 20);
            Label t = new Label();
            t.Text = schritte[i];
            t.Font = new Font("Segoe UI", 9f);
            t.SetBounds(44, y, 384, 34);
            p.Controls.Add(nr);
            p.Controls.Add(t);
            y += 34;
        }
        Button kopieren = new Button();
        kopieren.Text = "Beispiel kopieren";
        kopieren.Font = new Font("Segoe UI", 9f);
        kopieren.SetBounds(44, y + 4, 150, 28);
        kopieren.BackColor = Color.White;
        kopieren.Click += delegate
        {
            try { Clipboard.SetText(BEISPIEL); kopieren.Text = "Kopiert ✓"; } catch (Exception) { }
        };
        Button ordnerPfad = new Button();
        ordnerPfad.Text = "Ordnerpfad kopieren";
        ordnerPfad.Font = new Font("Segoe UI", 9f);
        ordnerPfad.SetBounds(204, y + 4, 160, 28);
        ordnerPfad.BackColor = Color.White;
        ordnerPfad.Click += delegate
        {
            try { Clipboard.SetText(Dienste.Arbeitsordner); ordnerPfad.Text = "Kopiert ✓"; } catch (Exception) { }
        };
        p.Controls.Add(kopieren);
        p.Controls.Add(ordnerPfad);
        return p;
    }

    protected override void OnShown(EventArgs e)
    {
        base.OnShown(e);
        Thread t = new Thread(StartenImHintergrund);
        t.IsBackground = true;
        t.Start();
    }

    void Status(string text)
    {
        if (InvokeRequired) { BeginInvoke(new Action<string>(Status), text); return; }
        status.Text = text;
    }

    void StartenImHintergrund()
    {
        try
        {
            Dienste.Umgebung();
            Dienste.Starten(Status);
            BeginInvoke(new Action(delegate
            {
                laeuft = true;
                balken.Style = ProgressBarStyle.Continuous;
                balken.Value = 100;
                status.Text = "Moodle läuft. Sie können jetzt in Claude arbeiten.\nDieses Fenster offen lassen (oder verkleinern).";
                oeffnen.Enabled = true;
                cronTakt.Start();
                Dienste.Cron();
                if (!hintergrund) Dienste.MoodleOeffnen();
            }));
        }
        catch (Exception ex)
        {
            Dienste.Log("Fehler: " + ex);
            BeginInvoke(new Action(delegate
            {
                balken.Style = ProgressBarStyle.Continuous;
                balken.Value = 0;
                status.ForeColor = Color.Firebrick;
                status.Text = ex.Message;
                Dienste.Beenden();
            }));
        }
    }

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        if (laeuft && !beendet && e.CloseReason == CloseReason.UserClosing)
        {
            DialogResult r = MessageBox.Show(this,
                "Moodle beenden?\n\nClaude kann dann nicht mehr auf Ihre Kurse zugreifen, bis Sie KI-Kursbauer Lokal wieder starten.",
                "KI-Kursbauer Lokal", MessageBoxButtons.YesNo, MessageBoxIcon.Question);
            if (r != DialogResult.Yes) { e.Cancel = true; WindowState = FormWindowState.Minimized; return; }
        }
        if (!beendet)
        {
            beendet = true;
            cronTakt.Stop();
            status.Text = "Wird beendet …";
            Refresh();
            Dienste.Beenden();
        }
        base.OnFormClosing(e);
    }
}
