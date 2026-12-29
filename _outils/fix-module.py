#!/usr/bin/env python3
"""Corrige sauvegarde-drive.js (requete Drive + erreurs completes)."""
from pathlib import Path

NOUVEAU = '''  function echapperQ(s) {
    return String(s).replace(/\\\\/g, "\\\\\\\\").replace(/'/g, String.fromCharCode(92) + "'");
  }

  function requete(url, options) {
    options = options || {};
    var action = options.action || "la requête";
    var opts = {};
    Object.keys(options).forEach(function (k) { if (k !== "action") opts[k] = options[k]; });
    var entetes = opts.headers || {};
    entetes.Authorization = "Bearer " + (jeton ? jeton.valeur : "");
    opts.headers = entetes;
    return fetch(url, opts).then(function (r) {
      if (r.status === 401) {
        jeton = null;
        throw new Error("Connexion Google expirée. Touche « Sauvegarder sur Google Drive » pour te reconnecter.");
      }
      if (!r.ok) {
        return r.text().then(function (t) {
          var texte = String(t || "");
          var details = "";
          try {
            var j = JSON.parse(texte);
            var err = j && j.error;
            if (err) {
              var parts = [];
              if (err.status) parts.push("statut : " + err.status);
              if (err.message) parts.push("message : " + err.message);
              (err.errors || []).forEach(function (e) {
                if (e.reason) parts.push("reason : " + e.reason);
                if (e.location) parts.push("location : " + e.location);
                if (e.locationType) parts.push("locationType : " + e.locationType);
                if (e.message && e.message !== err.message) parts.push("détail : " + e.message);
              });
              details = parts.join(" | ");
            }
          } catch (e) {}
          throw new Error("Google Drive a refusé (" + r.status + ") pour " + action + ". " +
            (details ? "Détails : " + details + ". " : "") +
            "Réponse complète : " + (texte || "(vide)"));
        });
      }
      if (r.status === 204) return null;
      return r.json();
    });
  }

  function trouverDossier() {
    var q = "name='" + echapperQ(DOSSIER) + "' and mimeType='application/vnd.google-apps.folder' and trashed=false";
    var url = API + "?q=" + encodeURIComponent(q) + "&spaces=drive&pageSize=10&orderBy=" +
      encodeURIComponent("createdTime") + "&fields=" + encodeURIComponent("files(id,name,createdTime)");
    return requete(url, { action: "la recherche du dossier « " + DOSSIER + " »" }).then(function (rep) {
      var f = (rep.files || [])[0];
      if (f && f.id) return f.id;
      return requete(API + "?fields=id", {
        method: "POST",
        action: "la création du dossier « " + DOSSIER + " »",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: DOSSIER,
          mimeType: "application/vnd.google-apps.folder",
          appProperties: { outils: "maison-julu" }
        })
      }).then(function (c) {
        if (!c || !c.id) throw new Error("Google Drive n'a pas renvoyé l'identifiant du dossier « " + DOSSIER + " ».");
        return c.id;
      });
    });
  }

  function nettoyer(dossierId) {
    var q = "'" + echapperQ(dossierId) + "' in parents and trashed=false and appProperties has { key='app' and value='" + echapperQ(APP) + "' }";
    var url = API + "?q=" + encodeURIComponent(q) + "&pageSize=100&orderBy=" +
      encodeURIComponent("createdTime desc") + "&fields=" + encodeURIComponent("files(id,name,createdTime)");
    return requete(url, { action: "la recherche des anciennes sauvegardes de cette appli" }).then(function (rep) {
      var fichiers = (rep.files || []).slice();
      /* Les 2 plus récentes sont gardées : on trie nous-mêmes par date de création, au cas où. */
      fichiers.sort(function (a, b) {
        return String(b.createdTime || "").localeCompare(String(a.createdTime || ""));
      });
      var anciens = fichiers.slice(MAX);
      return anciens.reduce(function (p, f) {
        return p.then(function (n) {
          return requete(API + "/" + encodeURIComponent(f.id), {
            method: "DELETE",
            action: "la suppression d'une ancienne sauvegarde (" + (f.name || f.id) + ")"
          }).then(function () { return n + 1; });
        });
      }, Promise.resolve(0));
    });
  }

'''

p = Path("sauvegarde-drive.js")
s = p.read_text(encoding="utf-8")
if "echapperQ" in s:
    print("deja corrige")
    raise SystemExit(0)

debut = s.index("  function requete(url, options) {")
fin = s.index("  function sauvegarderDrive() {")
s = s[:debut] + NOUVEAU + s[fin:]

old = '      dossierId = id;\n'
new = ('      if (!id) throw new Error("Dossier « " + DOSSIER + " » introuvable sur le Drive.");\n'
       '      dossierId = id;\n')
assert s.count(old) == 1
s = s.replace(old, new)

old = '        method: "POST",\n        headers: { "Content-Type": "multipart/related; boundary=" + limite },'
new = ('        method: "POST",\n        action: "l\'envoi de la sauvegarde sur le Drive",\n'
       '        headers: { "Content-Type": "multipart/related; boundary=" + limite },')
assert s.count(old) == 1
s = s.replace(old, new)

s = s.replace('box-sizing:border-box} eagle"', 'box-sizing:border-box}"')

p.write_text(s, encoding="utf-8")
print("corrige")
