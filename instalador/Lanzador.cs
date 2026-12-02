// AbarrotesPOS · lanzador de escritorio para Windows.
// Arranca el motor (Python portátil + tablero Streamlit) sin ventanas negras, espera a que
// responda y lo abre como app (Edge en modo aplicación). Botones para las tareas del dueño.
// C# 5 para compilar con el csc.exe de .NET Framework 4 que ya trae Windows 10/11.
// Uso oculto para pruebas automáticas:  AbarrotesPOS.exe --prueba  (sale con 0 si todo sirve)
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading;
using System.Windows.Forms;

[assembly: System.Reflection.AssemblyTitle("AbarrotesPOS")]
[assembly: System.Reflection.AssemblyProduct("AbarrotesPOS")]
[assembly: System.Reflection.AssemblyVersion("1.0.0.0")]

static class Programa
{
    static string raiz = AppDomain.CurrentDomain.BaseDirectory;
    static string python = Path.Combine(raiz, "python", "python.exe");
    static string app = Path.Combine(raiz, "app");
    static string registro = Path.Combine(raiz, "registro.txt");
    static Process motor;
    static int puerto;

    [STAThread]
    static int Main(string[] args)
    {
        if (args.Length > 0 && args[0] == "--prueba") return Prueba();
        Application.EnableVisualStyles();
        Application.Run(new Ventana());
        Detener();
        return 0;
    }

    static int Prueba()
    {
        try
        {
            if (Correr("-m pipeline.ejecutar", 300) != 0) return 2;
            if (!Arrancar()) return 3;
            Detener();
            return 0;
        }
        catch (Exception e) { File.AppendAllText(registro, e + Environment.NewLine); return 9; }
    }

    static int PuertoLibre()
    {
        for (int p = 8501; p < 8600; p++)
        {
            try { var l = new TcpListener(IPAddress.Loopback, p); l.Start(); l.Stop(); return p; }
            catch (SocketException) { }
        }
        return 8501;
    }

    public static string Url() { return "http://localhost:" + puerto; }

    public static bool Arrancar()
    {
        if (motor != null && !motor.HasExited) return true;
        puerto = PuertoLibre();
        var info = new ProcessStartInfo(python,
            "-m streamlit run tablero\\app.py --server.headless true --server.port " + puerto +
            " --browser.gatherUsageStats false --global.developmentMode false");
        info.WorkingDirectory = app;
        info.UseShellExecute = false;
        info.CreateNoWindow = true;
        info.RedirectStandardOutput = true;
        info.RedirectStandardError = true;
        info.EnvironmentVariables["PYTHONUTF8"] = "1";
        motor = Process.Start(info);
        motor.OutputDataReceived += (s, e) => Anotar(e.Data);
        motor.ErrorDataReceived += (s, e) => Anotar(e.Data);
        motor.BeginOutputReadLine();
        motor.BeginErrorReadLine();
        for (int i = 0; i < 180; i++)   // hasta 90 s la primera vez en una laptop lenta
        {
            if (motor.HasExited) return false;
            try
            {
                using (var w = new WebClient())
                    if (w.DownloadString(Url() + "/_stcore/health").Contains("ok")) return true;
            }
            catch (WebException) { }
            Thread.Sleep(500);
        }
        return false;
    }

    public static void AbrirTablero()
    {
        string[] edges = {
            @"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            @"C:\Program Files\Microsoft\Edge\Application\msedge.exe" };
        foreach (var e in edges)
            if (File.Exists(e)) { Process.Start(e, "--app=" + Url()); return; }
        Process.Start(Url());   // navegador predeterminado
    }

    public static int Correr(string argumentos, int segundos)
    {
        var info = new ProcessStartInfo(python, argumentos);
        info.WorkingDirectory = app;
        info.UseShellExecute = false;
        info.CreateNoWindow = true;
        info.RedirectStandardOutput = true;
        info.RedirectStandardError = true;
        info.EnvironmentVariables["PYTHONUTF8"] = "1";
        using (var p = Process.Start(info))
        {
            p.OutputDataReceived += (s, e) => Anotar(e.Data);
            p.ErrorDataReceived += (s, e) => Anotar(e.Data);
            p.BeginOutputReadLine();
            p.BeginErrorReadLine();
            if (!p.WaitForExit(segundos * 1000)) { p.Kill(); return 124; }
            p.WaitForExit();
            return p.ExitCode;
        }
    }

    public static event Action<string> Linea;

    static void Anotar(string texto)
    {
        if (texto == null) return;
        try { File.AppendAllText(registro, texto + Environment.NewLine); } catch (IOException) { }
        var h = Linea;
        if (h != null) h(texto);
    }

    public static void Detener()
    {
        if (motor == null || motor.HasExited) return;
        try
        {
            var t = Process.Start(new ProcessStartInfo("taskkill", "/T /F /PID " + motor.Id)
            { CreateNoWindow = true, UseShellExecute = false });
            t.WaitForExit(5000);
        }
        catch (Exception) { }
    }
}

class Ventana : Form
{
    Label estado = new Label();
    TextBox salida = new TextBox();
    Button[] botones;

    public Ventana()
    {
        Text = "AbarrotesPOS";
        Width = 560; Height = 470;
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(234, 241, 253);
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (Exception) { }

        var titulo = new Label { Text = "AbarrotesPOS", Font = new Font("Segoe UI", 18, FontStyle.Bold),
            ForeColor = Color.FromArgb(37, 99, 235), Left = 20, Top = 14, AutoSize = true };
        var sub = new Label { Text = "Cuánto vendes, qué te deja y cuánto vas a vender.",
            Font = new Font("Segoe UI", 10), Left = 22, Top = 52, AutoSize = true };
        estado.SetBounds(22, 80, 500, 22);
        estado.Font = new Font("Segoe UI", 10, FontStyle.Bold);
        estado.Text = "Arrancando el sistema…";
        Controls.AddRange(new Control[] { titulo, sub, estado });

        botones = new[] {
            Boton("Abrir tablero", 22, 112, delegate { Programa.AbrirTablero(); }),
            Boton("Cerrar la caja del día (demo)", 282, 112, delegate {
                Tarea("-m demo.caja_del_dia", "Caja del día cerrada. Recarga el tablero (tecla R)."); }),
            Boton("Cargar ventas de la tienda…", 22, 162, delegate { CargarVentas(); }),
            Boton("Volver a la demo", 282, 162, delegate {
                Tarea("-m extractores.ventas_cliente --quitar", "Listo: el tablero vuelve a la demo."); }),
            Boton("Actualizar análisis", 22, 212, delegate {
                Tarea("-m laboratorio.pronostico", "Pronóstico actualizado."); }),
            Boton("Salir", 282, 212, delegate { Close(); }),
        };
        foreach (var b in botones) Controls.Add(b);

        salida.SetBounds(22, 264, 500, 150);
        salida.Multiline = true; salida.ReadOnly = true; salida.ScrollBars = ScrollBars.Vertical;
        salida.Font = new Font("Consolas", 8.5f);
        Controls.Add(salida);
        Programa.Linea += Escribir;

        Habilitar(false);
        Shown += delegate { new Thread(Iniciar) { IsBackground = true }.Start(); };
    }

    Button Boton(string texto, int x, int y, EventHandler clic)
    {
        var b = new Button { Text = texto, Left = x, Top = y, Width = 240, Height = 40,
            Font = new Font("Segoe UI", 10), BackColor = Color.White, FlatStyle = FlatStyle.Flat };
        b.FlatAppearance.BorderColor = Color.FromArgb(37, 99, 235);
        b.Click += clic;
        return b;
    }

    void Iniciar()
    {
        bool ok = Programa.Arrancar();
        Invoke((MethodInvoker)delegate {
            estado.Text = ok ? "Listo. El tablero se abre solo; si lo cierras, usa “Abrir tablero”."
                             : "No arrancó. Revisa registro.txt en la carpeta del programa.";
            estado.ForeColor = ok ? Color.FromArgb(22, 101, 52) : Color.FromArgb(185, 28, 28);
            Habilitar(true);
            if (ok) Programa.AbrirTablero();
        });
    }

    void Tarea(string argumentos, string aviso)
    {
        Habilitar(false);
        estado.Text = "Trabajando…";
        new Thread(delegate () {
            int r = Programa.Correr(argumentos, 600);
            Invoke((MethodInvoker)delegate {
                estado.Text = r == 0 ? aviso : "Algo falló (ver el texto de abajo).";
                Habilitar(true);
            });
        }) { IsBackground = true }.Start();
    }

    void CargarVentas()
    {
        using (var d = new OpenFileDialog { Filter = "Ventas en CSV (*.csv)|*.csv",
            Title = "Elige el archivo de ventas (Excel → Guardar como → CSV UTF-8)" })
            if (d.ShowDialog() == DialogResult.OK)
                Tarea("-m extractores.ventas_cliente \"" + d.FileName + "\"",
                      "Ventas cargadas. Recarga el tablero (tecla R).");
    }

    void Habilitar(bool si) { foreach (var b in botones) b.Enabled = si || b.Text == "Salir"; }

    void Escribir(string texto)
    {
        if (IsDisposed) return;
        try { BeginInvoke((MethodInvoker)delegate { salida.AppendText(texto + "\r\n"); }); }
        catch (InvalidOperationException) { }
    }
}
