# Echoes of the Mist (Kondisi Pre-Fix dengan Cacat Logika)
# Objek Pengujian Narrative Reachability Testing

default bravery = 0
default has_key = False
default magic_power = 0

label start:
    scene bg forest_fog
    "Kabut tebal menyelimuti hutan terlarang. Anda berdiri di persimpangan jalan kuno."
    "Di hadapan Anda terdapat dua jalur yang membingungkan."

    menu:
        "Jalan setapak mana yang akan Anda pilih?"
        
        "Menuju reruntuhan kuil kuno":
            $ bravery += 1
            jump kuil_kuno
            
        "Menuju lembah jurang berkabut":
            jump lembah_jurang
            
        "Menyelidiki gua gelap di sebelah kiri":
            jump gua_gelap

label kuil_kuno:
    scene bg temple_ancient
    "Anda tiba di pelataran kuil kuno dengan pilar-pilar batu yang retak."
    "Sebuah gerbang megah terkunci rapat."

    menu:
        "Tindakan Anda di kuil:"
        
        "Buka gerbang dengan paksa":
            # BUG 1: Typo pada nama label target (Broken Jump)
            # Label asli adalah 'istana_depan', tetapi ditulis 'istana_dpn'
            jump istana_dpn
            
        "Cari jalan memutar melalui taman":
            jump taman_kuil

        "Gunakan mantra naga kuno" if magic_power >= 50:
            # BUG 5: Infeasible Path Guard (magic_power bernilai 0 di alur reachable)
            jump ending_secret_truth

label taman_kuil:
    scene bg garden
    "Di sudut taman, Anda menemukan sebuah pedang suci dan kunci emas!"
    $ has_key = True
    $ bravery += 2
    jump istana_depan

label istana_depan:
    scene bg castle_gate
    "Gerbang terbuka lebar memperlihatkan aula utama kerajaan kuno."
    "Raja Iblis telah menanti kehadiran Anda."
    
    if bravery >= 2:
        jump ending_good_hero
    else:
        jump ending_normal_survivor

label lembah_jurang:
    scene bg cliff
    "Jalan setapak terputus oleh jurang yang terjal dan licin."
    "Tanah di bawah kaki Anda mulai longsor!"
    
    menu:
        "Apa yang Anda lakukan?"
        
        "Melompat ke tebing seberang":
            jump ending_bad_trap
            
        "Merayap perlahan kembali ke persimpangan":
            jump start

label gua_gelap:
    scene bg cave
    "Anda melangkah masuk ke dalam gua yang dingin dan lembab."
    "Tetesan air bergema di kejauhan."
    
    # BUG 2: Dead-End (Jalur Buntu)
    # Penulis lupa memberikan jump atau return setelah narasi ini!
    "Anda terus berjalan menyusuri lorong yang gelap gulita..."
    # Softlock: pemain tidak memiliki opsi dan cerita tidak pernah berakhir!

# BUG 3 & 4: Unreachable Scenes & Unreachable Ending
label ruang_rahasia:
    scene bg secret_chamber
    "Anda menemukan altar tersembunyi yang menyimpan Kitab Kebenaran Dunia!"
    $ magic_power = 100
    jump ending_secret_truth

# === DAFTAR ENDINGS ===

label ending_good_hero:
    scene bg sunrise
    "Dengan keberanian dan pedang suci, Anda berhasil mengalahkan kegelapan!"
    "Selamat! Anda mencapai: Good Hero Ending."
    return

label ending_normal_survivor:
    scene bg village
    "Anda berhasil melarikan diri hidup-hidup, namun misteri kuil tetap terkubur selamanya."
    "Anda mencapai: Normal Survivor Ending."
    return

label ending_bad_trap:
    scene bg darkness
    "Anda tergelincir ke dasar jurang tanpa dasar..."
    "Game Over: Bad Trap Ending."
    return

label ending_secret_truth:
    scene bg truth
    "Misteri asal usul dunia terungkap sepenuhnya di hadapan Anda!"
    "Luar Biasa! Anda mencapai: Secret True Ending."
    return
