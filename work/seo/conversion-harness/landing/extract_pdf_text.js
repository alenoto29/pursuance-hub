/* swf-pdf-extract — estrattore text-layer PDF vanilla, zero dipendenze.
   Vincolo bundle Gutenberg: MAI il carattere dollar in questo file
   (niente template literal, niente anchor di fine riga nelle regex).
   Runtime richiesto: DecompressionStream + Blob + Response (browser moderni, Node 18+).
   Copertura dichiarata (vedi .tmp/pdf-structure-notes.md):
   xref classico + xref stream (predictor PNG) + ObjStm + FlateDecode +
   operatori testo Tj/TJ/quote/dquote + Form XObject (Do) + ToUnicode CMap.
   Tutto il resto degrada: ritorna { ok:false, reason } e il funnel passa al manuale. */
'use strict';
(function (root, factory) {
  var api = factory();
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  root.swfPdfExtract = api;
})(typeof self !== 'undefined' ? self : this, function () {

  var LATIN = 'latin1';

  function isWhite(c) { return c === 0x20 || c === 0x0a || c === 0x0d || c === 0x09 || c === 0x0c || c === 0x00; }
  function isDelim(c) {
    return c === 0x28 || c === 0x29 || c === 0x3c || c === 0x3e || c === 0x5b || c === 0x5d ||
           c === 0x7b || c === 0x7d || c === 0x2f || c === 0x25;
  }

  function bytesToLatin(bytes, start, end) {
    var out = '';
    for (var i = start; i < end; i++) { out += String.fromCharCode(bytes[i]); }
    return out;
  }

  /* ---------- inflate (FlateDecode) ---------- */

  function inflateBytes(bytes, format) {
    var ds = new DecompressionStream(format);
    var stream = new Blob([bytes]).stream().pipeThrough(ds);
    return new Response(stream).arrayBuffer().then(function (buf) { return new Uint8Array(buf); });
  }

  function flateDecode(bytes) {
    return inflateBytes(bytes, 'deflate').catch(function () {
      /* alcuni generatori scrivono deflate raw senza header zlib */
      return inflateBytes(bytes, 'deflate-raw');
    });
  }

  /* ---------- predictor PNG (xref stream) ---------- */

  function applyPredictor(data, params) {
    var predictor = params && params.Predictor ? params.Predictor : 1;
    if (predictor < 10) { return data; }
    var colors = params.Colors || 1;
    var bpc = params.BitsPerComponent || 8;
    var columns = params.Columns || 1;
    var bpp = Math.ceil(colors * bpc / 8);
    var rowLen = Math.ceil(colors * bpc * columns / 8);
    var rows = Math.floor(data.length / (rowLen + 1));
    var out = new Uint8Array(rows * rowLen);
    var prev = new Uint8Array(rowLen);
    for (var r = 0; r < rows; r++) {
      var filter = data[r * (rowLen + 1)];
      var src = r * (rowLen + 1) + 1;
      var dst = r * rowLen;
      for (var i = 0; i < rowLen; i++) {
        var raw = data[src + i];
        var left = i >= bpp ? out[dst + i - bpp] : 0;
        var up = prev[i];
        var upLeft = i >= bpp ? prev[i - bpp] : 0;
        var val;
        if (filter === 0) { val = raw; }
        else if (filter === 1) { val = raw + left; }
        else if (filter === 2) { val = raw + up; }
        else if (filter === 3) { val = raw + Math.floor((left + up) / 2); }
        else if (filter === 4) {
          var p = left + up - upLeft;
          var pa = Math.abs(p - left), pb = Math.abs(p - up), pc = Math.abs(p - upLeft);
          val = raw + (pa <= pb && pa <= pc ? left : (pb <= pc ? up : upLeft));
        } else { val = raw; }
        out[dst + i] = val & 0xff;
      }
      prev = out.subarray(dst, dst + rowLen);
    }
    return out;
  }

  /* ---------- lexer oggetti PDF ---------- */

  function Lexer(bytes, pos) { this.b = bytes; this.p = pos || 0; }

  Lexer.prototype.skipWs = function () {
    var b = this.b;
    while (this.p < b.length) {
      var c = b[this.p];
      if (isWhite(c)) { this.p++; }
      else if (c === 0x25) { /* commento */ while (this.p < b.length && b[this.p] !== 0x0a && b[this.p] !== 0x0d) { this.p++; } }
      else { break; }
    }
  };

  Lexer.prototype.readName = function () {
    var b = this.b, out = '';
    this.p++; /* slash */
    while (this.p < b.length) {
      var c = b[this.p];
      if (isWhite(c) || isDelim(c)) { break; }
      if (c === 0x23 && this.p + 2 < b.length) {
        out += String.fromCharCode(parseInt(bytesToLatin(b, this.p + 1, this.p + 3), 16));
        this.p += 3;
      } else { out += String.fromCharCode(c); this.p++; }
    }
    return { name: out };
  };

  Lexer.prototype.readLiteralString = function () {
    var b = this.b, depth = 1, out = [];
    this.p++; /* ( */
    while (this.p < b.length && depth > 0) {
      var c = b[this.p];
      if (c === 0x5c) { /* backslash */
        var n = b[this.p + 1];
        if (n === 0x6e) { out.push(0x0a); this.p += 2; }
        else if (n === 0x72) { out.push(0x0d); this.p += 2; }
        else if (n === 0x74) { out.push(0x09); this.p += 2; }
        else if (n === 0x62) { out.push(0x08); this.p += 2; }
        else if (n === 0x66) { out.push(0x0c); this.p += 2; }
        else if (n === 0x0a) { this.p += 2; }
        else if (n === 0x0d) { this.p += 2; if (b[this.p] === 0x0a) { this.p++; } }
        else if (n >= 0x30 && n <= 0x37) {
          var oct = 0, k = 0;
          this.p++;
          while (k < 3 && b[this.p] >= 0x30 && b[this.p] <= 0x37) { oct = oct * 8 + (b[this.p] - 0x30); this.p++; k++; }
          out.push(oct & 0xff);
        } else { out.push(n); this.p += 2; }
      } else if (c === 0x28) { depth++; out.push(c); this.p++; }
      else if (c === 0x29) { depth--; if (depth > 0) { out.push(c); } this.p++; }
      else { out.push(c); this.p++; }
    }
    return { str: out };
  };

  Lexer.prototype.readHexString = function () {
    var b = this.b, out = [], hex = '';
    this.p++; /* < */
    while (this.p < b.length && b[this.p] !== 0x3e) {
      var c = b[this.p];
      if (!isWhite(c)) { hex += String.fromCharCode(c); }
      this.p++;
    }
    this.p++; /* > */
    if (hex.length % 2 === 1) { hex += '0'; }
    for (var i = 0; i < hex.length; i += 2) { out.push(parseInt(hex.substr(i, 2), 16)); }
    return { str: out, hex: true };
  };

  /* Ritorna un token: {name}|{str}|{num}|{kw}|{dict}|{arr}|{ref} */
  Lexer.prototype.readToken = function () {
    this.skipWs();
    var b = this.b;
    if (this.p >= b.length) { return null; }
    var c = b[this.p];
    if (c === 0x2f) { return this.readName(); }
    if (c === 0x28) { return this.readLiteralString(); }
    if (c === 0x3c) {
      if (b[this.p + 1] === 0x3c) { this.p += 2; return { kw: '<<' }; }
      return this.readHexString();
    }
    if (c === 0x3e && b[this.p + 1] === 0x3e) { this.p += 2; return { kw: '>>' }; }
    if (c === 0x5b) { this.p++; return { kw: '[' }; }
    if (c === 0x5d) { this.p++; return { kw: ']' }; }
    if (c === 0x7b) { this.p++; return { kw: '{' }; }
    if (c === 0x7d) { this.p++; return { kw: '}' }; }
    if ((c >= 0x30 && c <= 0x39) || c === 0x2b || c === 0x2d || c === 0x2e) {
      var start = this.p;
      this.p++;
      while (this.p < b.length && ((b[this.p] >= 0x30 && b[this.p] <= 0x39) || b[this.p] === 0x2e || b[this.p] === 0x2d || b[this.p] === 0x2b)) { this.p++; }
      return { num: parseFloat(bytesToLatin(b, start, this.p)) };
    }
    /* keyword alfabetica */
    var s = this.p;
    while (this.p < b.length && !isWhite(b[this.p]) && !isDelim(b[this.p])) { this.p++; }
    if (this.p === s) { this.p++; return { kw: String.fromCharCode(c) }; }
    return { kw: bytesToLatin(b, s, this.p) };
  };

  /* Parser oggetti composti con lookahead per riferimenti "N G R" */
  Lexer.prototype.readObject = function () {
    var tok = this.readToken();
    return this.buildObject(tok);
  };

  Lexer.prototype.buildObject = function (tok) {
    if (tok === null) { return null; }
    if (tok.kw === '<<') {
      var dict = {};
      for (;;) {
        var key = this.readToken();
        if (key === null || key.kw === '>>') { break; }
        if (key.name === undefined) { continue; }
        dict[key.name] = this.readObject();
      }
      return { dict: dict };
    }
    if (tok.kw === '[') {
      var arr = [];
      for (;;) {
        var it = this.readToken();
        if (it === null || it.kw === ']') { break; }
        arr.push(this.buildObject(it));
      }
      return { arr: arr };
    }
    if (tok.num !== undefined && Number.isInteger(tok.num) && tok.num >= 0) {
      /* possibile "N G R" */
      var save = this.p;
      var t2 = this.readToken();
      if (t2 && t2.num !== undefined && Number.isInteger(t2.num)) {
        var save2 = this.p;
        var t3 = this.readToken();
        if (t3 && t3.kw === 'R') { return { ref: tok.num, gen: t2.num }; }
        this.p = save2;
        this.pushback = t2; /* non usato: torniamo indietro col puntatore */
        this.p = save;
        return tok;
      }
      this.p = save;
      return tok;
    }
    return tok;
  };

  /* ---------- documento: xref + fetch oggetti ---------- */

  function PdfDoc(bytes) {
    this.bytes = bytes;
    this.xref = {};      /* num -> {offset} | {stm, idx} */
    this.trailer = {};
    this.cache = {};
    this.objStmCache = {};
  }

  PdfDoc.prototype.findStartXref = function () {
    var b = this.bytes;
    var tail = bytesToLatin(b, Math.max(0, b.length - 2048), b.length);
    var idx = tail.lastIndexOf('startxref');
    if (idx < 0) { throw new Error('startxref non trovato'); }
    var m = tail.slice(idx + 9).match(/\d+/);
    if (!m) { throw new Error('offset startxref non trovato'); }
    return parseInt(m[0], 10);
  };

  PdfDoc.prototype.parseXrefAt = function (offset, seen) {
    if (seen[offset]) { return Promise.resolve(); }
    seen[offset] = true;
    var lex = new Lexer(this.bytes, offset);
    lex.skipWs();
    var head = bytesToLatin(this.bytes, lex.p, Math.min(lex.p + 4, this.bytes.length));
    if (head.indexOf('xref') === 0) { return this.parseXrefTable(lex, seen); }
    return this.parseXrefStream(offset, seen);
  };

  PdfDoc.prototype.parseXrefTable = function (lex, seen) {
    var self = this;
    lex.p += 4; /* "xref" */
    for (;;) {
      lex.skipWs();
      var tok = lex.readToken();
      if (tok === null) { break; }
      if (tok.kw === 'trailer') {
        var tdict = lex.readObject();
        var trailer = tdict && tdict.dict ? tdict.dict : {};
        for (var k in trailer) { if (self.trailer[k] === undefined) { self.trailer[k] = trailer[k]; } }
        var chain = Promise.resolve();
        if (trailer.XRefStm && trailer.XRefStm.num !== undefined) {
          chain = chain.then(function () { return self.parseXrefAt(trailer.XRefStm.num, seen); });
        }
        if (trailer.Prev && trailer.Prev.num !== undefined) {
          chain = chain.then(function () { return self.parseXrefAt(trailer.Prev.num, seen); });
        }
        return chain;
      }
      if (tok.num === undefined) { break; }
      var start = tok.num;
      var countTok = lex.readToken();
      if (!countTok || countTok.num === undefined) { break; }
      var count = countTok.num;
      for (var i = 0; i < count; i++) {
        lex.skipWs();
        var line = bytesToLatin(this.bytes, lex.p, lex.p + 18);
        lex.p += 18;
        var type = line.charAt(17);
        if (type === 'n' && this.xref[start + i] === undefined) {
          this.xref[start + i] = { offset: parseInt(line.slice(0, 10), 10) };
        }
      }
    }
    return Promise.resolve();
  };

  PdfDoc.prototype.parseXrefStream = function (offset, seen) {
    var self = this;
    var parsed = this.parseIndirectAt(offset);
    if (!parsed || !parsed.obj || !parsed.obj.dict || !parsed.streamStart) {
      return Promise.reject(new Error('xref stream illeggibile'));
    }
    var dict = parsed.obj.dict;
    return this.getStreamBytes(parsed).then(function (data) {
      var w = (dict.W && dict.W.arr ? dict.W.arr : []).map(function (x) { return x.num || 0; });
      var size = dict.Size ? dict.Size.num : 0;
      var index = [];
      if (dict.Index && dict.Index.arr) {
        for (var i = 0; i < dict.Index.arr.length; i += 2) {
          index.push([dict.Index.arr[i].num, dict.Index.arr[i + 1].num]);
        }
      } else { index.push([0, size]); }
      var rowLen = w[0] + w[1] + w[2];
      var pos = 0;
      for (var s = 0; s < index.length; s++) {
        var startNum = index[s][0], cnt = index[s][1];
        for (var j = 0; j < cnt; j++) {
          if (pos + rowLen > data.length) { break; }
          var f1 = 0, f2 = 0, f3 = 0, k;
          for (k = 0; k < w[0]; k++) { f1 = f1 * 256 + data[pos++]; }
          if (w[0] === 0) { f1 = 1; }
          for (k = 0; k < w[1]; k++) { f2 = f2 * 256 + data[pos++]; }
          for (k = 0; k < w[2]; k++) { f3 = f3 * 256 + data[pos++]; }
          var num = startNum + j;
          if (self.xref[num] === undefined) {
            if (f1 === 1) { self.xref[num] = { offset: f2 }; }
            else if (f1 === 2) { self.xref[num] = { stm: f2, idx: f3 }; }
          }
        }
      }
      for (var key in dict) { if (self.trailer[key] === undefined) { self.trailer[key] = dict[key]; } }
      if (dict.Prev && dict.Prev.num !== undefined) { return self.parseXrefAt(dict.Prev.num, seen); }
    });
  };

  /* Parsa "N G obj <oggetto> [stream]" a offset dato. */
  PdfDoc.prototype.parseIndirectAt = function (offset) {
    var lex = new Lexer(this.bytes, offset);
    var t1 = lex.readToken(); /* num */
    var t2 = lex.readToken(); /* gen */
    var t3 = lex.readToken(); /* obj */
    if (!t3 || t3.kw !== 'obj') { return null; }
    var obj = lex.readObject();
    lex.skipWs();
    var kw = bytesToLatin(this.bytes, lex.p, lex.p + 6);
    var res = { obj: obj, num: t1 ? t1.num : -1 };
    if (kw === 'stream') {
      var p = lex.p + 6;
      if (this.bytes[p] === 0x0d) { p++; }
      if (this.bytes[p] === 0x0a) { p++; }
      res.streamStart = p;
    }
    return res;
  };

  PdfDoc.prototype.resolve = function (val) {
    if (val && val.ref !== undefined) { return this.getObject(val.ref); }
    return Promise.resolve(val);
  };

  PdfDoc.prototype.getObject = function (num) {
    var self = this;
    if (this.cache[num]) { return this.cache[num]; }
    var entry = this.xref[num];
    var promise;
    if (!entry) { promise = Promise.resolve(null); }
    else if (entry.offset !== undefined) {
      var parsed = this.parseIndirectAt(entry.offset);
      if (parsed && parsed.streamStart) {
        parsed.doc = this;
        parsed.obj._stream = parsed; /* aggancio per getStreamBytes */
      }
      promise = Promise.resolve(parsed ? parsed.obj : null);
    } else {
      promise = this.getObjStm(entry.stm).then(function (items) {
        return items && items[entry.idx] !== undefined ? items[entry.idx] : null;
      });
    }
    this.cache[num] = promise;
    return promise;
  };

  PdfDoc.prototype.getObjStm = function (stmNum) {
    var self = this;
    if (this.objStmCache[stmNum]) { return this.objStmCache[stmNum]; }
    var promise = this.getObject(stmNum).then(function (obj) {
      if (!obj || !obj.dict || !obj._stream) { return []; }
      return self.getStreamBytes(obj._stream).then(function (data) {
        var n = obj.dict.N ? obj.dict.N.num : 0;
        var first = obj.dict.First ? obj.dict.First.num : 0;
        var headLex = new Lexer(data, 0);
        var offsets = [];
        for (var i = 0; i < n; i++) {
          var onum = headLex.readToken();
          var ooff = headLex.readToken();
          offsets.push([onum.num, ooff.num]);
        }
        var items = [];
        for (var j = 0; j < n; j++) {
          var lx = new Lexer(data, first + offsets[j][1]);
          items.push(lx.readObject());
        }
        return items;
      });
    });
    this.objStmCache[stmNum] = promise;
    return promise;
  };

  /* Decodifica lo stream di un oggetto parsato con parseIndirectAt */
  PdfDoc.prototype.getStreamBytes = function (parsed) {
    var self = this;
    var dict = parsed.obj.dict;
    return this.resolve(dict.Length).then(function (lenObj) {
      var len = lenObj && lenObj.num !== undefined ? lenObj.num : null;
      var start = parsed.streamStart;
      var raw;
      if (len !== null && start + len <= self.bytes.length) {
        raw = self.bytes.subarray(start, start + len);
      } else {
        /* fallback: cerca endstream */
        var hay = bytesToLatin(self.bytes, start, Math.min(start + 5000000, self.bytes.length));
        var endIdx = hay.indexOf('endstream');
        raw = self.bytes.subarray(start, start + (endIdx < 0 ? 0 : endIdx));
      }
      var filters = [];
      if (dict.Filter) {
        if (dict.Filter.name) { filters = [dict.Filter.name]; }
        else if (dict.Filter.arr) { filters = dict.Filter.arr.map(function (f) { return f.name; }); }
      }
      var parms = [];
      if (dict.DecodeParms) {
        if (dict.DecodeParms.dict) { parms = [dict.DecodeParms.dict]; }
        else if (dict.DecodeParms.arr) { parms = dict.DecodeParms.arr.map(function (d) { return d && d.dict ? d.dict : null; }); }
      }
      var chain = Promise.resolve(raw);
      filters.forEach(function (f, fi) {
        chain = chain.then(function (data) {
          if (f === 'FlateDecode' || f === 'Fl') {
            return flateDecode(data).then(function (inflated) {
              var pd = parms[fi];
              if (pd) {
                var np = {};
                for (var k in pd) { np[k] = pd[k] && pd[k].num !== undefined ? pd[k].num : pd[k]; }
                return applyPredictor(inflated, np);
              }
              return inflated;
            });
          }
          if (f === 'DCTDecode' || f === 'JPXDecode' || f === 'CCITTFaxDecode') { return new Uint8Array(0); /* immagini: irrilevanti */ }
          if (f === 'ASCIIHexDecode') {
            var hex = bytesToLatin(data, 0, data.length).replace(/[^0-9a-fA-F]/g, '');
            var out = new Uint8Array(Math.floor(hex.length / 2));
            for (var i = 0; i < out.length; i++) { out[i] = parseInt(hex.substr(i * 2, 2), 16); }
            return out;
          }
          throw new Error('filtro non supportato: ' + f);
        });
      });
      return chain;
    });
  };

  /* ---------- ToUnicode CMap ---------- */

  function parseToUnicode(data) {
    var text = bytesToLatin(data, 0, data.length);
    var map = {};
    var reChar = /beginbfchar([\s\S]*?)endbfchar/g;
    var reRange = /beginbfrange([\s\S]*?)endbfrange/g;
    var reHex = /<([0-9A-Fa-f]+)>/g;
    var m, body, pair;
    function hexToStr(hex) {
      var out = '';
      for (var i = 0; i + 4 <= hex.length; i += 4) {
        var cu = parseInt(hex.substr(i, 4), 16);
        if (cu !== 0) { out += String.fromCharCode(cu); }
      }
      if (hex.length === 2) { out += String.fromCharCode(parseInt(hex, 16)); }
      return out;
    }
    while ((m = reChar.exec(text)) !== null) {
      body = m[1];
      var toks = body.match(reHex) || [];
      for (pair = 0; pair + 1 < toks.length; pair += 2) {
        var src = parseInt(toks[pair].slice(1, -1), 16);
        map[src] = hexToStr(toks[pair + 1].slice(1, -1));
      }
    }
    while ((m = reRange.exec(text)) !== null) {
      body = m[1];
      /* forma: <lo> <hi> <dstStart>  oppure  <lo> <hi> [<d1> <d2> ...]
         (l'array puo estendersi su molte righe: scan token-wise, non line-wise) */
      var reTok = /<([0-9A-Fa-f]+)>|\[|\]/g;
      var toks = [];
      var t;
      while ((t = reTok.exec(body)) !== null) { toks.push(t[1] !== undefined ? { hex: t[1] } : { br: t[0] }); }
      var i2 = 0;
      while (i2 + 1 < toks.length) {
        if (!toks[i2].hex || !toks[i2 + 1].hex) { i2++; continue; }
        var lo = parseInt(toks[i2].hex, 16);
        var hi = parseInt(toks[i2 + 1].hex, 16);
        var next = toks[i2 + 2];
        if (next && next.br === '[') {
          var j = i2 + 3, code = lo;
          while (j < toks.length && toks[j].br !== ']') {
            if (toks[j].hex) { map[code] = hexToStr(toks[j].hex); code++; }
            j++;
          }
          i2 = j + 1;
        } else if (next && next.hex) {
          var dstHex = next.hex;
          var base = parseInt(dstHex, 16);
          for (var c = lo; c <= hi && c - lo < 65536; c++) {
            var target = base + (c - lo);
            map[c] = hexToStr(target.toString(16).padStart(dstHex.length, '0'));
          }
          i2 += 3;
        } else { i2 += 2; }
      }
    }
    return map;
  }

  /* ---------- font ---------- */

  function loadFont(doc, fontRefOrDict) {
    return doc.resolve(fontRefOrDict).then(function (fontObj) {
      if (!fontObj || !fontObj.dict) { return { twoByte: false, map: null }; }
      var fd = fontObj.dict;
      var isType0 = fd.Subtype && fd.Subtype.name === 'Type0';
      if (!fd.ToUnicode) { return { twoByte: isType0, map: null }; }
      return doc.resolve(fd.ToUnicode).then(function (tu) {
        if (!tu || !tu._stream) { return { twoByte: isType0, map: null }; }
        return doc.getStreamBytes(tu._stream).then(function (data) {
          return { twoByte: isType0, map: parseToUnicode(data) };
        }).catch(function () { return { twoByte: isType0, map: null }; });
      });
    });
  }

  function loadFonts(doc, resourcesDict) {
    if (!resourcesDict) { return Promise.resolve({}); }
    return doc.resolve(resourcesDict).then(function (res) {
      if (!res || !res.dict || !res.dict.Font) { return {}; }
      return doc.resolve(res.dict.Font).then(function (fontDict) {
        if (!fontDict || !fontDict.dict) { return {}; }
        var names = Object.keys(fontDict.dict);
        var fonts = {};
        var chain = Promise.resolve();
        names.forEach(function (nm) {
          chain = chain.then(function () {
            return loadFont(doc, fontDict.dict[nm]).then(function (f) { fonts[nm] = f; });
          });
        });
        return chain.then(function () { return fonts; });
      });
    });
  }

  /* ---------- interprete content stream ---------- */

  function decodeString(codes, font) {
    var out = '';
    if (font && font.twoByte) {
      for (var i = 0; i + 1 < codes.length; i += 2) {
        var cid = codes[i] * 256 + codes[i + 1];
        if (font.map && font.map[cid] !== undefined) { out += font.map[cid]; }
        /* CID senza mapping: scarto (meglio buco che garbage) */
      }
      return out;
    }
    for (var j = 0; j < codes.length; j++) {
      var c = codes[j];
      if (font && font.map && font.map[c] !== undefined) { out += font.map[c]; }
      else { out += String.fromCharCode(c); }
    }
    return out;
  }

  function runContent(doc, data, resources, sink, depth) {
    if (depth > 6) { return Promise.resolve(); }
    return loadFonts(doc, resources).then(function (fonts) {
      var lex = new Lexer(data, 0);
      var stack = [];
      var font = null;
      var pendingXObjects = [];
      for (;;) {
        var tok;
        try { tok = lex.readToken(); } catch (e) { break; }
        if (tok === null) { break; }
        if (tok.kw !== undefined && tok.kw !== '<<' && tok.kw !== '[' ) {
          var op = tok.kw;
          if (op === 'Tf') {
            var fname = null;
            for (var i = stack.length - 1; i >= 0; i--) {
              if (stack[i] && stack[i].name !== undefined) { fname = stack[i].name; break; }
            }
            font = fname && fonts[fname] ? fonts[fname] : null;
          } else if (op === 'Tj') {
            var s = stack[stack.length - 1];
            if (s && s.str) { sink.text(decodeString(s.str, font)); }
          } else if (op === 'TJ') {
            var arr = stack[stack.length - 1];
            if (arr && arr.arr) {
              for (var a = 0; a < arr.arr.length; a++) {
                var el = arr.arr[a];
                if (el && el.str) { sink.text(decodeString(el.str, font)); }
                else if (el && el.num !== undefined && el.num < -180) { sink.text(' '); }
              }
            }
          } else if (op === "'" || op === '"') {
            var q = stack[stack.length - 1];
            sink.newline();
            if (q && q.str) { sink.text(decodeString(q.str, font)); }
          } else if (op === 'Td' || op === 'TD') {
            var ty = stack[stack.length - 1];
            if (ty && ty.num !== undefined && ty.num !== 0) { sink.newline(); }
            else { sink.text(' '); }
          } else if (op === 'T*') { sink.newline(); }
          else if (op === 'Tm') {
            var yTok = stack[stack.length - 1];
            var y = yTok && yTok.num !== undefined ? yTok.num : null;
            if (sink.lastY !== null && y !== null && Math.abs(y - sink.lastY) > 0.5) { sink.newline(); }
            else { sink.text(' '); }
            sink.lastY = y;
          } else if (op === 'BT') { sink.lastY = null; }
          else if (op === 'ET') { sink.newline(); }
          else if (op === 'Do') {
            var xname = stack[stack.length - 1];
            if (xname && xname.name !== undefined) { pendingXObjects.push(xname.name); }
          } else if (op === 'BI') {
            /* inline image: salta fino a EI */
            var b = lex.b;
            while (lex.p < b.length - 1) {
              if (b[lex.p] === 0x45 && b[lex.p + 1] === 0x49 && (lex.p + 2 >= b.length || isWhite(b[lex.p + 2]))) { lex.p += 2; break; }
              lex.p++;
            }
          }
          stack.length = 0;
        } else {
          stack.push(lex.buildObject(tok));
          if (stack.length > 32) { stack.shift(); }
        }
      }
      /* Form XObject: ricorsione con le loro Resources */
      if (pendingXObjects.length === 0) { return; }
      return doc.resolve(resources).then(function (res) {
        if (!res || !res.dict || !res.dict.XObject) { return; }
        return doc.resolve(res.dict.XObject).then(function (xoDict) {
          if (!xoDict || !xoDict.dict) { return; }
          var chain = Promise.resolve();
          pendingXObjects.forEach(function (nm) {
            chain = chain.then(function () {
              if (!xoDict.dict[nm]) { return; }
              return doc.resolve(xoDict.dict[nm]).then(function (xo) {
                if (!xo || !xo.dict || !xo._stream) { return; }
                if (!xo.dict.Subtype || xo.dict.Subtype.name !== 'Form') { return; }
                return doc.getStreamBytes(xo._stream).then(function (xdata) {
                  sink.newline();
                  return runContent(doc, xdata, xo.dict.Resources || resources, sink, depth + 1);
                }).catch(function () {});
              });
            });
          });
          return chain;
        });
      });
    });
  }

  /* ---------- pagine ---------- */

  function collectPages(doc, nodeRef, out, depth, inheritedRes) {
    if (depth > 32 || out.length > 64) { return Promise.resolve(); }
    return doc.resolve(nodeRef).then(function (node) {
      if (!node || !node.dict) { return; }
      var res = node.dict.Resources || inheritedRes || null;
      var type = node.dict.Type ? node.dict.Type.name : null;
      if (type === 'Page') {
        if (!node.dict.Resources && res) { node.dict.Resources = res; }
        out.push(node);
        return;
      }
      var kids = node.dict.Kids;
      if (!kids) { return; }
      return doc.resolve(kids).then(function (kidsObj) {
        if (!kidsObj || !kidsObj.arr) { return; }
        var chain = Promise.resolve();
        kidsObj.arr.forEach(function (k) {
          chain = chain.then(function () { return collectPages(doc, k, out, depth + 1, res); });
        });
        return chain;
      });
    });
  }

  function pageText(doc, page, sink) {
    var contents = page.dict.Contents;
    if (!contents) { return Promise.resolve(); }
    return doc.resolve(contents).then(function (c) {
      var parts = [];
      if (c && c.arr) { parts = c.arr; }
      else if (c) { parts = [contents]; }
      var buffers = [];
      var chain = Promise.resolve();
      parts.forEach(function (p) {
        chain = chain.then(function () {
          return doc.resolve(p).then(function (stmObj) {
            if (!stmObj || !stmObj._stream) { return; }
            return doc.getStreamBytes(stmObj._stream).then(function (d) { buffers.push(d); }).catch(function () {});
          });
        });
      });
      return chain.then(function () {
        if (buffers.length === 0) { return; }
        var total = 0;
        buffers.forEach(function (bf) { total += bf.length + 1; });
        var merged = new Uint8Array(total);
        var off = 0;
        buffers.forEach(function (bf) { merged.set(bf, off); off += bf.length; merged[off] = 0x0a; off++; });
        return runContent(doc, merged, page.dict.Resources, sink, 0);
      });
    });
  }

  /* ---------- entry point ---------- */

  var MAX_BYTES = 15 * 1024 * 1024;

  function extractText(arrayBuffer) {
    var result = { ok: false, text: '', reason: '' };
    return Promise.resolve().then(function () {
      if (typeof DecompressionStream === 'undefined') {
        result.reason = 'no_decompression_stream';
        return result;
      }
      var bytes = new Uint8Array(arrayBuffer);
      if (bytes.length > MAX_BYTES) { result.reason = 'file_too_big'; return result; }
      if (bytesToLatin(bytes, 0, 5) !== '%PDF-') { result.reason = 'not_pdf'; return result; }
      var doc = new PdfDoc(bytes);
      if (bytesToLatin(bytes, 0, bytes.length > 4096 ? 4096 : bytes.length).indexOf('/Encrypt') >= 0 ||
          bytesToLatin(bytes, Math.max(0, bytes.length - 4096), bytes.length).indexOf('/Encrypt') >= 0) {
        result.reason = 'encrypted'; return result;
      }
      var startOffset;
      try { startOffset = doc.findStartXref(); } catch (e) { result.reason = 'no_xref'; return result; }
      return doc.parseXrefAt(startOffset, {}).then(function () {
        if (!doc.trailer.Root) { result.reason = 'no_root'; return result; }
        return doc.resolve(doc.trailer.Root).then(function (rootObj) {
          if (!rootObj || !rootObj.dict || !rootObj.dict.Pages) { result.reason = 'no_pages'; return result; }
          var pages = [];
          return collectPages(doc, rootObj.dict.Pages, pages, 0).then(function () {
            if (pages.length === 0) { result.reason = 'no_pages'; return result; }
            var chunks = [];
            var sink = {
              lastY: null,
              text: function (s) { if (s) { chunks.push(s); } },
              newline: function () {
                if (chunks.length > 0 && chunks[chunks.length - 1] !== '\n') { chunks.push('\n'); }
              }
            };
            var chain = Promise.resolve();
            pages.forEach(function (pg) {
              chain = chain.then(function () {
                return pageText(doc, pg, sink).then(function () { sink.newline(); }).catch(function () {});
              });
            });
            return chain.then(function () {
              var text = chunks.join('');
              text = text.replace(/[ \t]+/g, ' ').replace(/ ?\n ?/g, '\n').replace(/\n{3,}/g, '\n\n');
              result.text = text;
              result.ok = text.length > 0;
              if (!result.ok) { result.reason = 'no_text'; }
              return result;
            });
          });
        });
      });
    }).catch(function (e) {
      result.ok = false;
      result.reason = 'parse_error: ' + (e && e.message ? e.message : 'unknown');
      return result;
    });
  }

  /* ---------- gate qualita + mapping campi (inventory: references/bill-fixtures-inventory.md) ---------- */

  var MIN_TEXT_CHARS = 400;
  var ANCHOR_LABELS = /POD|PDR|kWh|Smc|consumo/i;

  function parseItalianNumber(s) {
    /* "2.267,67" -> 2267.67 ; "4.314" -> 4314 ; "585" -> 585 */
    var clean = s.replace(/\./g, '').replace(/,/g, '.');
    var n = parseFloat(clean);
    return isNaN(n) ? null : n;
  }

  function countMatches(text, re) {
    var m = text.match(re);
    return m ? m.length : 0;
  }

  function detectServiceType(text) {
    var kwhScore = countMatches(text, /kWh/g) + countMatches(text, /Codice POD|\bPOD\b/g) * 3;
    var smcScore = countMatches(text, /Smc/gi) + countMatches(text, /Codice PDR|\bPDR\b/g) * 3;
    if (kwhScore >= smcScore * 3 && kwhScore > 0) { return 'luce'; }
    if (smcScore >= kwhScore * 3 && smcScore > 0) { return 'gas'; }
    return null; /* ambiguo (possibile dual, nessuna fixture: non si prefilla) */
  }

  /* ordine = specificita; niente substring nudi (inventory: "eni" matcha "conveniente") */
  var SUPPLIER_TOKENS = [
    { re: /E\.ON/i, name: 'E.ON' },
    { re: /Plenitude/i, name: 'Plenitude' },
    { re: /Iren Mercato|\bIREN\b/, name: 'Iren' },
    { re: /Edison Energia|\bEdison\b/, name: 'Edison' }
  ];

  function detectSupplier(text) {
    for (var i = 0; i < SUPPLIER_TOKENS.length; i++) {
      if (SUPPLIER_TOKENS[i].re.test(text)) { return SUPPLIER_TOKENS[i].name; }
    }
    return null;
  }

  function detectAnnualConsumption(text) {
    /* E.ON */
    var m = text.match(/Il tuo consumo annuo aggiornato ([0-9.,]+) (kWh|Smc)/i);
    if (m) { return { value: parseItalianNumber(m[1]), unit: m[2] }; }
    /* Plenitude */
    m = text.match(/In un anno hai consumato ([0-9.,]+) (kWh|Smc)/i);
    if (m) { return { value: parseItalianNumber(m[1]), unit: m[2] }; }
    /* Iren: somma consumi per fascia F1+F2+F3 (coincide col totale annuo non distinto) */
    var re = /in fascia F[123] ([0-9.]+)\(/g;
    var sum = 0, count = 0, fm;
    while ((fm = re.exec(text)) !== null) {
      var v = parseItalianNumber(fm[1]);
      if (v !== null) { sum += v; count++; }
    }
    if (count >= 2) { return { value: sum, unit: /Smc/i.test(text) && !/kWh/.test(text) ? 'Smc' : 'kWh' }; }
    return null;
  }

  /* ---------- spesa mensile (estensione decisione 3.2, 2026-07-06) ----------
     Tre rotte per-supplier, tutte deterministiche, sempre editabili dallo user:
     - Iren: "Spesa annua sostenuta (Iva compresa)" / 12 (rotta originale 3.2)
     - E.ON: blocco storico "PERIODO DI RIFERIMENTO SPESA ANNUA" (finestra lunga,
       multi-stagione: la stagionalita si media da sola) / mesi del periodo dichiarato
     - Plenitude: "Totale bolletta" del periodo fatturato, riportato ad annuo con
       pesi stagionali fissi per il gas (bolletta invernale non annualizzata naive) */

  var DAY_MS = 86400000;
  var MESI_IT = { gennaio: 0, febbraio: 1, marzo: 2, aprile: 3, maggio: 4, giugno: 5,
                  luglio: 6, agosto: 7, settembre: 8, ottobre: 9, novembre: 10, dicembre: 11 };
  /* peso % del mese sul consumo gas annuo di un cliente residenziale tipo con
     riscaldamento autonomo (profilo nazionale, elaborazione su profili di prelievo
     standard tipo ARERA/SNAM). Somma = 100. Vedi references/bill-fixtures-inventory.md */
  var GAS_MONTH_WEIGHTS = [17, 14, 11, 7, 4, 3, 2, 2, 3, 7, 13, 17];

  function spendSane(monthly) { return monthly !== null && monthly >= 5 && monthly <= 1000; }
  function round2(n) { return Math.round(n * 100) / 100; }

  function daysBetween(a, b) { return Math.round((b - a) / DAY_MS) + 1; }

  /* frazione della spesa gas annua coperta dal periodo [start, end] (UTC) */
  function gasSeasonFraction(start, end) {
    var frac = 0;
    var cur = new Date(Date.UTC(start.getUTCFullYear(), start.getUTCMonth(), 1));
    while (cur <= end) {
      var y = cur.getUTCFullYear(), mo = cur.getUTCMonth();
      var monthEnd = new Date(Date.UTC(y, mo + 1, 0));
      var from = start > cur ? start : cur;
      var to = end < monthEnd ? end : monthEnd;
      var dim = monthEnd.getUTCDate();
      frac += (daysBetween(from, to) / dim) * (GAS_MONTH_WEIGHTS[mo] / 100);
      cur = new Date(Date.UTC(y, mo + 1, 1));
    }
    return frac;
  }

  function detectMonthlySpend(text, supplier, serviceType) {
    var m, monthly;
    if (supplier === 'Iren') {
      /* semantica certa: spesa annua dichiarata (Iva compresa) / 12 */
      if (!/Spesa annua sostenuta/i.test(text)) { return null; }
      m = text.match(/Spesa dal [0-9/]+ al [0-9/]+ ([0-9.,]+)/);
      if (!m) { return null; }
      var annual = parseItalianNumber(m[1]);
      if (annual === null || annual <= 0) { return null; }
      monthly = round2(annual / 12);
      return spendSane(monthly) ? monthly : null;
    }
    if (supplier === 'E.ON') {
      /* storico spesa su finestra lunga: importo / mesi effettivi del periodo */
      m = text.match(/PERIODO DI RIFERIMENTO SPESA ANNUA\s*([0-9]{1,2}) ([a-zà]+) ([0-9]{4}) - ([0-9]{1,2}) ([a-zà]+) ([0-9]{4})\s*([0-9.,]+) ?€/i);
      if (!m) { return null; }
      var m1 = MESI_IT[m[2].toLowerCase()], m2 = MESI_IT[m[5].toLowerCase()];
      if (m1 === undefined || m2 === undefined) { return null; }
      var from = new Date(Date.UTC(parseInt(m[3], 10), m1, parseInt(m[1], 10)));
      var to = new Date(Date.UTC(parseInt(m[6], 10), m2, parseInt(m[4], 10)));
      var months = Math.round(daysBetween(from, to) / 30.44);
      if (months < 10 || months > 26) { return null; } /* finestra corta = non media le stagioni */
      var amount = parseItalianNumber(m[7]);
      if (amount === null || amount <= 0) { return null; }
      monthly = round2(amount / months);
      return spendSane(monthly) ? monthly : null;
    }
    if (supplier === 'Plenitude') {
      /* totale della singola bolletta -> annuo via pesi stagionali (gas) o pro-rata giorni (luce) */
      m = text.match(/Periodo di fatturazione:\s*dal ([0-9]{2})\/([0-9]{2})\/([0-9]{4}) al ([0-9]{2})\/([0-9]{2})\/([0-9]{4})/i);
      if (!m) { return null; }
      var pStart = new Date(Date.UTC(parseInt(m[3], 10), parseInt(m[2], 10) - 1, parseInt(m[1], 10)));
      var pEnd = new Date(Date.UTC(parseInt(m[6], 10), parseInt(m[5], 10) - 1, parseInt(m[4], 10)));
      var days = daysBetween(pStart, pEnd);
      if (days < 20 || days > 100) { return null; } /* fuori dal range mono/bimestrale plausibile */
      var tm = text.match(/Totale bolletta\s*([0-9.,]+) ?€/i);
      if (!tm) { return null; }
      var total = parseItalianNumber(tm[1]);
      if (total === null || total <= 0) { return null; }
      var annualized;
      if (serviceType === 'gas') {
        var frac = gasSeasonFraction(pStart, pEnd);
        if (frac <= 0) { return null; }
        annualized = total / frac;
      } else {
        annualized = total / days * 365;
      }
      monthly = round2(annualized / 12);
      return spendSane(monthly) ? monthly : null;
    }
    return null;
  }

  /* ---------- prezzi attuali: quota consumi (€/kWh|Smc) + quota fissa (€/mese) ----------
     Valori "tutto incluso" cosi come la bolletta li dichiara (vendita + rete + oneri).
     Informativi: NON entrano nel badge risparmio (perimetro diverso dalle offerte,
     che mostrano solo materia energia + CCV). */

  function priceSane(unit, fixed) {
    if (unit !== null && (unit < 0.03 || unit > 3)) { return false; }
    if (fixed !== null && (fixed < 1 || fixed > 80)) { return false; }
    return true;
  }

  function detectCurrentPrices(text, supplier) {
    var unit = null, fixed = null, m;
    if (supplier === 'E.ON') {
      /* "Spesa totale quota consumi 148,57 kWh x 0,239409 €/kWh 35,57 €" */
      m = text.match(/Spesa totale quota consumi [0-9.,]+ (?:kWh|Smc) x ([0-9.,]+) €\/(?:kWh|Smc)/i);
      if (m) { unit = parseItalianNumber(m[1]); }
      /* "Spesa totale quota fissa 1 mese x 20,420000 €/mese 20,42 €" */
      m = text.match(/Spesa totale quota fissa [0-9.,]+ mese x ([0-9.,]+) €\/mese/i);
      if (m) { fixed = parseItalianNumber(m[1]); }
    } else if (supplier === 'Plenitude') {
      /* scontrino energia, valori su righe successive:
         "QUOTA PER CONSUMI 296 Smc\n215,44 €\n0,727838\n€/Smc" */
      m = text.match(/QUOTA PER CONSUMI [0-9.,]+ (?:kWh|Smc)\s*\n[0-9.,]+ €\s*\n([0-9.,]+)\s*\n€\/(?:kWh|Smc)/i);
      if (m) { unit = parseItalianNumber(m[1]); }
      /* "QUOTA FISSA 2 mesi\n31,75 €\n15,875000\n€/mese" */
      m = text.match(/QUOTA FISSA [0-9.,]+ mes[ei]\s*\n[0-9.,]+ €\s*\n([0-9.,]+)\s*\n€\/mese/i);
      if (m) { fixed = parseItalianNumber(m[1]); }
    }
    if (!priceSane(unit, fixed)) { return { unit: null, fixed: null }; }
    return { unit: unit, fixed: fixed };
  }

  /* ---------- fasce orarie F1/F2/F3 (solo luce; informativo, il ranking resta monorario) ---------- */

  function detectFasce(text) {
    /* E.ON: "F1: 741,203 kWh - F2: 702,660 kWh - F3: 823,804 kWh" */
    var m = text.match(/F1: ?([0-9.,]+) kWh - F2: ?([0-9.,]+) kWh - F3: ?([0-9.,]+) kWh/);
    if (m) {
      var f1 = parseItalianNumber(m[1]), f2 = parseItalianNumber(m[2]), f3 = parseItalianNumber(m[3]);
      if (f1 !== null && f2 !== null && f3 !== null) { return { f1: f1, f2: f2, f3: f3 }; }
    }
    /* Iren: righe "in fascia F1 1.082(25%)" */
    var re = /in fascia F([123]) ([0-9.,]+)\(/g;
    var found = {}, fm;
    while ((fm = re.exec(text)) !== null) {
      var v = parseItalianNumber(fm[2]);
      if (v !== null && found['f' + fm[1]] === undefined) { found['f' + fm[1]] = v; }
    }
    if (found.f1 !== undefined && found.f2 !== undefined && found.f3 !== undefined) {
      return { f1: found.f1, f2: found.f2, f3: found.f3 };
    }
    return null;
  }

  /* Entry point per la landing: upload -> campi prefill oppure degrado a manuale.
     Ritorna { ok, reason, fields } — fields presenti solo se il gate passa;
     ogni campo puo essere null (nessun match = niente prefill, mai valori inventati). */
  function analyzeBill(arrayBuffer) {
    return extractText(arrayBuffer).then(function (res) {
      if (!res.ok) { return { ok: false, reason: res.reason || 'no_text', fields: null }; }
      var text = res.text;
      if (text.length < MIN_TEXT_CHARS || !ANCHOR_LABELS.test(text)) {
        return { ok: false, reason: 'gate_failed', fields: null };
      }
      var supplier = detectSupplier(text);
      var consumption = detectAnnualConsumption(text);
      var serviceType = detectServiceType(text);
      var prices = detectCurrentPrices(text, supplier);
      return {
        ok: true,
        reason: '',
        fields: {
          service_type: serviceType,
          supplier: supplier,
          annual_consumption: consumption ? consumption.value : null,
          consumption_unit: consumption ? consumption.unit : null,
          monthly_spend: detectMonthlySpend(text, supplier, serviceType),
          fasce: detectFasce(text),
          current_unit_price: prices.unit,
          current_fixed_fee: prices.fixed
        }
      };
    });
  }

  return { extractText: extractText, analyzeBill: analyzeBill, MAX_BYTES: MAX_BYTES };
});
