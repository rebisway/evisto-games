"""Where the lanterns of the district hang: they light what is around them and wear a halo."""

LAMPS = ((-9.9, 2.65, 15.0), (-9.6, 6.9, 38.0), (7.97, 8.05, 38.07), (-4.55, 3.55, 3.6), (-5.6, 2.9, 8.4), (-5.6, 2.9, 11.4), (-5.6, 2.9, 17.2), (-5.6, 2.9, 21.6),
         (-2.38, 2.9, 27.75), (2.38, 2.9, 27.75), (-1.35, 3.35, 31.5), (1.35, 3.35, 31.5),
         (5.55, 4.3, 12.4), (5.55, 4.3, 21.6), (4.6, 3.55, 6.4))

CODE = """
const int LAMPS = %d;
const vec3 LAMP_AT[LAMPS] = vec3[LAMPS](%s);
""" % (len(LAMPS), ", ".join("vec3(%.2f, %.2f, %.2f)" % p for p in LAMPS))
